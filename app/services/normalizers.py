"""
Normalization functions for domains, LinkedIn URLs, and company names.
"""

import re
import unicodedata
from typing import Optional
from urllib.parse import urlparse

from app.config.logging_config import get_logger

logger = get_logger(__name__)

# Domains that are fake company domains (social media, job boards, etc.)
FAKE_DOMAIN_BLOCKLIST = {
    "linkedin.com",
    "naukri.com",
    "facebook.com",
    "instagram.com",
    "twitter.com",
    "x.com",
    "google.com",
    "bit.ly",
    "linktr.ee",
    "wa.me",
    "play.google.com",
    "youtube.com",
    "whatsapp.com",
    "telegram.org",
    "t.me",
    "medium.com",
    "blogger.com",
    "wordpress.com",
    "github.com",
    "gitlab.com",
}

# Company name suffixes to strip for comparison
NAME_SUFFIXES = {
    "pvt", "private", "ltd", "limited", "inc", "llc", "llp",
    "technologies", "technology", "solutions", "services", "systems",
    "software", "india", "global", "international", "corporation", "corp",
    "company", "co", "group", "enterprises", "enterprise", "labs",
    "innovations", "innovation", "digital", "analytics", "data", "cloud"
}


def normalize_domain(url: Optional[str]) -> Optional[str]:
    """
    Normalize a website URL to a clean domain.

    Handles:
    - Lowercasing
    - Stripping http(s)://, www., paths, query strings, ports, trailing slashes
    - Extracting registrable domain from subdomains (careers.acme.com -> acme.com)
    - Handling country TLDs (co.in, com.au, etc.)
    - Treating empty strings, "N/A", "-" as None
    - Blocklisting fake domains

    Args:
        url: The website URL to normalize

    Returns:
        Normalized domain or None if invalid/blocked
    """
    if not url or url.strip() in ("", "N/A", "-", "n/a"):
        return None

    url = url.strip()

    # Parse URL
    try:
        parsed = urlparse(url if "://" in url else f"http://{url}")
        domain = parsed.hostname or ""
    except Exception:
        return None

    # Lowercase
    domain = domain.lower()

    # Remove www.
    if domain.startswith("www."):
        domain = domain[4:]

    # Extract registrable domain (handle subdomains)
    parts = domain.split(".")
    compound_suffixes = {
        "co.in", "com.in", "org.in", "net.in", "gov.in",
        "co.uk", "org.uk", "com.au", "net.au", "org.au",
        "co.nz", "com.br", "com.sg", "co.jp",
    }
    if len(parts) >= 3 and ".".join(parts[-2:]) in compound_suffixes:
        domain = ".".join(parts[-3:])
    elif len(parts) >= 2:
        domain = ".".join(parts[-2:])

    if domain in FAKE_DOMAIN_BLOCKLIST:
        logger.debug(f"Blocked fake domain: {domain}")
        return None

    return domain if domain else None


def normalize_linkedin_url(url: Optional[str]) -> Optional[str]:
    """
    Normalize a LinkedIn company or profile URL.

    Handles:
    - Lowercasing
    - Preserving /company/slug and /in/profile paths
    - Removing trailing slashes, query strings, country subdomains
    - Ignoring /showcase/ and /school/ pages

    Args:
        url: The LinkedIn URL to normalize

    Returns:
        Normalized LinkedIn URL or None if invalid
    """
    if not url or url.strip() in ("", "N/A", "-", "n/a"):
        return None

    url = url.strip()

    # Parse URL
    try:
        parsed = urlparse(url if "://" in url else f"https://{url}")
        path = parsed.path
    except Exception:
        return None

    # Lowercase
    path = path.lower()

    # Remove trailing slash
    path = path.rstrip("/")

    # Remove query string
    path = path.split("?")[0]

    # Remove country subdomain (in.linkedin.com -> linkedin.com)
    if parsed.netloc:
        netloc = parsed.hostname.lower() if parsed.hostname else ""
        if netloc.startswith(("in.", "uk.", "us.")):
            netloc = "linkedin.com"
        elif netloc != "linkedin.com" and not netloc.endswith(".linkedin.com"):
            return None
    else:
        return None

    # Ignore showcase and school pages
    if "/showcase/" in path or "/school/" in path:
        return None

    # Preserve both company URLs and personal profile URLs.
    if not path.startswith(("/company/", "/in/")):
        return None

    return f"https://{netloc}{path}"


def normalize_name(name: Optional[str]) -> str:
    """
    Normalize a company name for comparison.

    Handles:
    - Casefolding
    - Unicode normalization
    - Removing punctuation
    - Stripping common suffixes (Pvt, Ltd, Inc, etc.)

    Note: This is for comparison only. Store the original readable name.

    Args:
        name: The company name to normalize

    Returns:
        Normalized name for comparison
    """
    if not name:
        return ""

    # Unicode normalize
    name = unicodedata.normalize("NFKD", name)

    # Casefold for case-insensitive comparison
    name = name.casefold()

    # Remove punctuation (keep alphanumeric and spaces)
    name = re.sub(r"[^\w\s]", " ", name)

    # Normalize whitespace
    name = " ".join(name.split())

    # Strip suffixes
    words = name.split()
    filtered_words = [w for w in words if w not in NAME_SUFFIXES]
    name = " ".join(filtered_words)

    return name


def normalize_lead_key(linkedin_url: Optional[str], email: Optional[str], name: Optional[str], company: Optional[str]) -> str:
    """
    Generate a unique lead key for deduplication.

    Priority: LinkedIn	URL > email > "name|company"

    Args:
        linkedin_url: LinkedIn profile URL
        email: Email address
        name: Full name
        company: Company name

    Returns:
        Normalized lead key
    """
    normalized_linkedin_url = normalize_linkedin_url(linkedin_url)
    if normalized_linkedin_url:
        return normalized_linkedin_url
    if email:
        return email.lower().strip()
    if name and company:
        return f"{name.lower().strip()}|{company.lower().strip()}"
    if name:
        return name.lower().strip()
    return ""
