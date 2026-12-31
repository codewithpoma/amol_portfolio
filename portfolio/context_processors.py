from django.conf import settings
from django.utils import timezone

from . import content


def site(request):
    """Details that every page needs, such as contact links and the public address."""
    return {
        "site": {
            "name": content.NAME,
            "job_title": content.JOB_TITLE,
            "tagline": content.TAGLINE,
            "description": content.META_DESCRIPTION,
            "email": content.EMAIL,
            "phones": content.PHONES,
            "location": content.LOCATION,
            "github_url": content.GITHUB_URL,
            "linkedin_url": content.LINKEDIN_URL,
            "nav": content.NAVIGATION,
            "url": settings.SITE_URL,
            "canonical": settings.SITE_URL + request.path,
            "year": timezone.localdate().year,
        }
    }
