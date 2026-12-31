import json

from django.conf import settings
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.safestring import mark_safe

from . import content
from .forms import ContactForm
from .services import notify_owner, within_rate_limit

CONTACT_SUCCESS = "Thank you. Your message has been received."


def json_ld(data):
    """Serialize structured data so that it is safe inside a <script> element."""
    text = json.dumps(data, ensure_ascii=False)
    for char, escaped in (("<", "\\u003C"), (">", "\\u003E"), ("&", "\\u0026")):
        text = text.replace(char, escaped)
    return mark_safe(text)


def render_home(request, form, status=200):
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": content.NAME,
        "jobTitle": content.JOB_TITLE,
        "description": content.META_DESCRIPTION,
        "url": f"{settings.SITE_URL}/",
        "email": f"mailto:{content.EMAIL}",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Mumbai",
            "addressRegion": "Maharashtra",
            "addressCountry": "IN",
        },
        "sameAs": [content.GITHUB_URL, content.LINKEDIN_URL],
        "knowsAbout": ["Python", "Django", "REST APIs", "PostgreSQL"],
    }
    return render(
        request,
        "portfolio/index.html",
        {
            "form": form,
            "skills": content.SKILLS,
            "experience": content.EXPERIENCE,
            "featured_projects": content.featured_projects(),
            "other_projects": content.other_projects(),
            "project_filters": content.PROJECT_FILTERS,
            "services": content.SERVICES,
            "certifications": content.CERTIFICATIONS,
            "education": content.EDUCATION,
            "structured_data": json_ld(person),
        },
        status=status,
    )


def index(request):
    return render_home(request, ContactForm())


def project_detail(request, slug):
    project = content.get_project(slug)
    if project is None:
        raise Http404("No such project")
    return render(request, "portfolio/project_detail.html", {"project": project})


def submit_contact(request):
    """Handle a contact form submission."""
    contact_url = reverse("home") + "#contact"
    if request.method != "POST":
        return redirect(contact_url)

    form = ContactForm(request.POST)
    if not form.is_valid():
        return render_home(request, form)

    if form.is_spam:
        # Answer as usual, so that the sender does not learn about the trap.
        messages.success(request, CONTACT_SUCCESS)
        return redirect(contact_url)

    if not within_rate_limit(request):
        form.add_error(
            None,
            "You have sent several messages in a short time. "
            f"Please try again later, or write to {content.EMAIL}.",
        )
        return render_home(request, form, status=429)

    notify_owner(form.save())
    messages.success(request, CONTACT_SUCCESS)
    return redirect(contact_url)


def robots_txt(request):
    return render(request, "robots.txt", content_type="text/plain")


def sitemap_xml(request):
    return render(
        request,
        "sitemap.xml",
        {"projects": content.featured_projects()},
        content_type="application/xml",
    )
