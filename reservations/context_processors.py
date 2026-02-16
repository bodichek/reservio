"""
Custom context processors for template rendering.
"""
from .branding import get_branding_context


def branding(request):
    """Inject branding variables into all templates."""
    return get_branding_context()
