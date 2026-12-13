from app.services.normalizers import (
    normalize_domain,
    normalize_lead_key,
    normalize_linkedin_url,
)


def test_normalize_domain_strips_subdomains_and_paths():
    assert normalize_domain("https://careers.acme.com/jobs") == "acme.com"


def test_normalize_domain_preserves_compound_country_suffix():
    assert normalize_domain("careers.acme.co.in/jobs") == "acme.co.in"


def test_normalize_domain_blocks_social_domains_after_normalization():
    assert normalize_domain("https://careers.linkedin.com/jobs") is None


def test_normalize_linkedin_url_rejects_lookalike_hosts():
    assert normalize_linkedin_url("https://notlinkedin.com/in/person") is None


def test_invalid_linkedin_url_falls_back_to_email_for_lead_key():
    assert normalize_lead_key(
        "https://notlinkedin.com/in/person",
        " User@Example.com ",
        "User Name",
        "Example",
    ) == "user@example.com"
