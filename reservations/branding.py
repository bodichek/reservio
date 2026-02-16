"""
White-label branding configuration.
Customize these settings for each client deployment.
"""
import os

# === ZÁKLADNÍ BRANDING ===
BRAND_NAME = os.environ.get("BRAND_NAME", "Padel Courts")
BRAND_TAGLINE = os.environ.get("BRAND_TAGLINE", "Rezervační systém kurtů")
BRAND_LOGO_URL = os.environ.get("BRAND_LOGO_URL", "")  # URL nebo cesta k logu

# === BARVY (Bootstrap CSS proměnné) ===
BRAND_PRIMARY_COLOR = os.environ.get("BRAND_PRIMARY_COLOR", "#198754")  # zelená
BRAND_SECONDARY_COLOR = os.environ.get("BRAND_SECONDARY_COLOR", "#6c757d")

# === KONTAKTNÍ ÚDAJE ===
BRAND_EMAIL = os.environ.get("BRAND_EMAIL", "")
BRAND_PHONE = os.environ.get("BRAND_PHONE", "")
BRAND_ADDRESS = os.environ.get("BRAND_ADDRESS", "")

# === PROVOZNÍ NASTAVENÍ ===
BRAND_SPORT_TYPE = os.environ.get("BRAND_SPORT_TYPE", "padel")  # padel, tenis, squash, badminton
BRAND_CURRENCY = os.environ.get("BRAND_CURRENCY", "Kč")
BRAND_TIMEZONE = os.environ.get("BRAND_TIMEZONE", "Europe/Prague")

# === SOCIÁLNÍ SÍTĚ ===
BRAND_FACEBOOK = os.environ.get("BRAND_FACEBOOK", "")
BRAND_INSTAGRAM = os.environ.get("BRAND_INSTAGRAM", "")

# === PRÁVNÍ ===
BRAND_COMPANY_NAME = os.environ.get("BRAND_COMPANY_NAME", "")
BRAND_ICO = os.environ.get("BRAND_ICO", "")


def get_branding_context():
    """Returns branding context for templates."""
    return {
        'brand_name': BRAND_NAME,
        'brand_tagline': BRAND_TAGLINE,
        'brand_logo_url': BRAND_LOGO_URL,
        'brand_primary_color': BRAND_PRIMARY_COLOR,
        'brand_secondary_color': BRAND_SECONDARY_COLOR,
        'brand_email': BRAND_EMAIL,
        'brand_phone': BRAND_PHONE,
        'brand_address': BRAND_ADDRESS,
        'brand_sport_type': BRAND_SPORT_TYPE,
        'brand_facebook': BRAND_FACEBOOK,
        'brand_instagram': BRAND_INSTAGRAM,
        'brand_company_name': BRAND_COMPANY_NAME,
    }
