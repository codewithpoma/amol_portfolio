"""Contact form helpers that do not depend on how the page is rendered."""

import hashlib
import logging

from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMessage

logger = logging.getLogger(__name__)


def client_address(request):
    """
    Address of the visitor.

    X-Forwarded-For can be forged, except for the last entry, which our own proxy
    adds. It is used only when the site is configured to run behind a proxy.
    """
    if settings.BEHIND_PROXY:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        last = forwarded.split(",")[-1].strip()
        if last:
            return last
    return request.META.get("REMOTE_ADDR", "")


def within_rate_limit(request):
    """
    Count this message and report whether the sender is still within the limit.

    Counts are kept in the default cache. With Django's in-memory cache each server
    process counts separately, so the real limit is per process.
    """
    digest = hashlib.sha256(client_address(request).encode()).hexdigest()
    key = f"contact-rate-{digest}"
    cache.add(key, 0, timeout=settings.CONTACT_RATE_WINDOW)
    try:
        return cache.incr(key) <= settings.CONTACT_RATE_LIMIT
    except ValueError:  # the entry expired between the two calls
        return True


def notify_owner(message):
    """Email a saved message. A failure is logged; the message is already stored."""
    email = EmailMessage(
        subject=f"New portfolio contact: {message.subject}",
        body=(
            "You have received a new contact message from your portfolio website.\n\n"
            f"Name: {message.name}\n"
            f"Email: {message.email}\n"
            f"Subject: {message.subject}\n\n"
            f"Message:\n{message.message}\n\n"
            f"Sent at: {message.timestamp:%Y-%m-%d %H:%M %Z}\n"
        ),
        to=[settings.CONTACT_RECIPIENT_EMAIL],
        reply_to=[message.email],
    )
    try:
        email.send()
    except Exception:
        logger.exception("Could not email contact message %s", message.pk)
        return False
    return True
