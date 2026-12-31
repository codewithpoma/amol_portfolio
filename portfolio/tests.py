import json
import os
import re
import subprocess
import sys
import time
from unittest.mock import patch
from xml.etree import ElementTree

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core import mail, signing
from django.core.cache import cache
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from . import content
from .forms import MESSAGE_MAX_LENGTH, TIMESTAMP_SALT
from .models import ContactMessage
from .services import client_address
from .views import CONTACT_SUCCESS, json_ld

# The tests check pages, not the server they run on, so they also pass when the
# environment holds production settings.
plain_settings = override_settings(
    SECURE_SSL_REDIRECT=False,
    SITE_URL="https://example.com",
    CONTACT_RECIPIENT_EMAIL="owner@example.com",
    STORAGES={
        **settings.STORAGES,
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    },
)


def timestamp(seconds_ago=60):
    return signing.dumps(time.time() - seconds_ago, salt=TIMESTAMP_SALT)


@plain_settings
class PageTests(TestCase):
    def test_home_page_has_every_section_in_the_navigation(self):
        html = self.client.get(reverse("home")).content.decode()
        for section, _ in content.NAVIGATION:
            self.assertIn(f'<section id="{section}"', html)
        self.assertEqual(html.count("<h1"), 1)

    def test_every_project_is_on_the_home_page(self):
        response = self.client.get(reverse("home"))
        for project in content.PROJECTS:
            self.assertContains(response, escape(project.title))

    def test_project_pages(self):
        for project in content.featured_projects():
            with self.subTest(project.slug):
                url = reverse("project_detail", args=[project.slug])
                response = self.client.get(url)
                self.assertContains(response, escape(project.title))
                self.assertContains(
                    response,
                    f'<link rel="canonical" href="https://example.com{url}">',
                    html=True,
                )

    def test_projects_without_a_page_return_404(self):
        for slug in ("unknown", content.other_projects()[0].slug):
            response = self.client.get(reverse("project_detail", args=[slug]))
            self.assertEqual(response.status_code, 404)

    def test_static_files_used_by_the_pages_exist(self):
        paths = [reverse("home")] + [
            reverse("project_detail", args=[p.slug]) for p in content.featured_projects()
        ]
        for path in paths:
            html = self.client.get(path).content.decode()
            files = set(re.findall(r"/static/([\w./-]+)", html))
            self.assertIn("css/style.css", files)
            for name in files:
                self.assertIsNotNone(finders.find(name), name)

    def test_links_within_the_home_page_have_a_target(self):
        html = self.client.get(reverse("home")).content.decode()
        ids = set(re.findall(r'id="([^"]+)"', html))
        for target in set(re.findall(r'href="/?#([^"]+)"', html)):
            self.assertIn(target, ids)

    def test_404_page(self):
        response = self.client.get("/missing/")
        self.assertContains(response, "Page not found", status_code=404)

    def test_500_page_renders_without_context(self):
        self.assertIn("Something went wrong", render_to_string("500.html"))


@plain_settings
class SearchEngineTests(TestCase):
    def test_robots_txt_names_the_sitemap(self):
        response = self.client.get("/robots.txt")
        self.assertTrue(response["Content-Type"].startswith("text/plain"))
        self.assertContains(response, "Sitemap: https://example.com/sitemap.xml")

    def test_sitemap_lists_pages_that_exist(self):
        root = ElementTree.fromstring(self.client.get("/sitemap.xml").content)
        urls = [element.text for element in root.iter() if element.tag.endswith("loc")]
        self.assertEqual(len(urls), 1 + len(content.featured_projects()))
        for url in urls:
            path = url.removeprefix("https://example.com")
            self.assertEqual(self.client.get(path).status_code, 200)

    def test_structured_data_is_valid_json(self):
        html = self.client.get(reverse("home")).content.decode()
        data = re.search(r'ld\+json">(.*?)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(data)["name"], content.NAME)

    def test_structured_data_cannot_close_the_script_element(self):
        text = json_ld({"name": "</script>"})
        self.assertNotIn("<", text)
        self.assertEqual(json.loads(text), {"name": "</script>"})


@plain_settings
class ContactFormTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def send(self, **changes):
        data = {
            "name": "Asha",
            "email": "asha@example.com",
            "subject": "Project enquiry",
            "message": "Hello",
            "website": "",
            "rendered_at": timestamp(),
            **changes,
        }
        return self.client.post(reverse("submit_contact"), data, follow=True)

    def test_valid_message_is_saved_and_emailed(self):
        response = self.send()
        self.assertRedirects(response, "/#contact")
        self.assertContains(response, CONTACT_SUCCESS)
        self.assertEqual(ContactMessage.objects.get().email, "asha@example.com")
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
        self.assertEqual(mail.outbox[0].reply_to, ["asha@example.com"])

    def test_email_failure_keeps_the_message_and_is_logged(self):
        with (
            patch("portfolio.services.EmailMessage.send", side_effect=OSError),
            self.assertLogs("portfolio.services", "ERROR"),
        ):
            response = self.send()
        self.assertContains(response, CONTACT_SUCCESS)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_fields_are_rejected_and_input_is_kept(self):
        for changes in (
            {"name": ""},
            {"email": "not-an-email"},
            {"message": " "},
            {"message": "x" * (MESSAGE_MAX_LENGTH + 1)},
        ):
            with self.subTest(list(changes)):
                response = self.send(**changes)
                self.assertContains(response, 'aria-invalid="true"')
                self.assertContains(response, "Project enquiry")
        self.assertFalse(ContactMessage.objects.exists())

    def test_line_breaks_in_the_subject_are_removed(self):
        self.send(subject="Hi\nBcc: someone@example.com")
        self.assertEqual(
            mail.outbox[0].subject,
            "New portfolio contact: Hi Bcc: someone@example.com",
        )

    def test_filled_trap_field_is_ignored_quietly(self):
        response = self.send(website="https://spam.example")
        self.assertContains(response, CONTACT_SUCCESS)
        self.assertFalse(ContactMessage.objects.exists())
        self.assertEqual(mail.outbox, [])

    def test_form_sent_too_quickly_is_rejected(self):
        self.assertContains(self.send(rendered_at=timestamp(0)), "very quick")
        self.assertFalse(ContactMessage.objects.exists())

    def test_forged_timestamp_is_rejected_and_replaced(self):
        for value in ("", "123"):
            response = self.send(rendered_at=value)
            self.assertContains(response, "could not be verified")
            fresh = response.context["form"]["rendered_at"].value()
            signing.loads(fresh, salt=TIMESTAMP_SALT)
        self.assertFalse(ContactMessage.objects.exists())

    def test_rate_limit(self):
        for _ in range(settings.CONTACT_RATE_LIMIT):
            self.send()
        self.assertEqual(self.send().status_code, 429)
        self.assertEqual(ContactMessage.objects.count(), settings.CONTACT_RATE_LIMIT)

    def test_get_returns_to_the_form(self):
        self.assertRedirects(self.client.get(reverse("submit_contact")), "/#contact")

    def test_csrf_token_is_required(self):
        client = self.client_class(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("submit_contact")).status_code, 403)


class ClientAddressTests(SimpleTestCase):
    def setUp(self):
        self.request = RequestFactory().get(
            "/", REMOTE_ADDR="10.0.0.1", HTTP_X_FORWARDED_FOR="1.1.1.1, 2.2.2.2"
        )

    @override_settings(BEHIND_PROXY=False)
    def test_forwarded_header_is_ignored_without_a_proxy(self):
        self.assertEqual(client_address(self.request), "10.0.0.1")

    @override_settings(BEHIND_PROXY=True)
    def test_last_forwarded_address_is_used_behind_a_proxy(self):
        self.assertEqual(client_address(self.request), "2.2.2.2")


class ProductionSettingsTests(SimpleTestCase):
    """Load the settings in a new process, with a controlled environment."""

    production = {
        "DJANGO_DEBUG": "False",
        "DJANGO_SECRET_KEY": "kT9-" * 16 + "abcdefghij",
        "DJANGO_ALLOWED_HOSTS": "example.com",
        "DB_ENGINE": "sqlite3",
        "DJANGO_SECURE_SSL_REDIRECT": "True",
        "DJANGO_SECURE_HSTS_SECONDS": "3600",
    }

    def check(self, **changes):
        return subprocess.run(
            [sys.executable, "manage.py", "check", "--deploy", "--fail-level", "ERROR"],
            cwd=settings.BASE_DIR,
            env={**os.environ, **self.production, **changes},
            capture_output=True,
            text=True,
        )

    def test_production_settings_pass_the_deployment_check(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        # Subdomains and preloading are deliberate, later choices for the domain owner.
        warnings = set(re.findall(r"security\.W\d+", result.stderr))
        self.assertLessEqual(warnings, {"security.W005", "security.W021"})

    def test_missing_secret_key_stops_the_server(self):
        result = self.check(DJANGO_SECRET_KEY="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY", result.stderr)

    def test_mistyped_debug_value_stops_the_server(self):
        self.assertNotEqual(self.check(DJANGO_DEBUG="Flase").returncode, 0)
