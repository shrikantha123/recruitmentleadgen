from app.schemas.mindcase import MindcaseFundingInput
from app.sources.leads_finder import _is_lead_record
from app.sources.linkedin import LinkedInSource
from app.sources.naukri import NaukriSource


def test_linkedin_maps_actor_output_field_names():
    source = object.__new__(LinkedInSource)

    mapped = source.map_item(
        {
            "job_id": "123",
            "job_title": "Software Engineer",
            "job_url": "https://linkedin.com/jobs/view/123",
            "company_name": "Example Co",
            "company_website": "https://careers.example.co.in/jobs",
            "posted_date": "2026-12-01",
            "is_actively_hiring": True,
            "num_applicants": 12,
            "job_poster_name": "Recruiter",
            "job_poster_profile_url": "https://linkedin.com/in/recruiter",
        }
    )

    assert mapped["job_id"] == "123"
    assert mapped["title"] == "Software Engineer"
    assert mapped["job_url"].endswith("/123")
    assert mapped["company_domain"] == "example.co.in"
    assert mapped["posted_date"] == "2026-12-01"
    assert mapped["is_actively_hiring"] is True
    assert mapped["num_applicants"] == "12"
    assert mapped["poster_name"] == "Recruiter"


def test_naukri_maps_actor_output_field_names():
    source = object.__new__(NaukriSource)

    mapped = source.map_item(
        {
            "jobId": "456",
            "title": "Python Engineer",
            "portalUrl": "https://naukri.com/job-listings/456",
            "companyId": 123,
            "companyName": "Example Co",
            "companyWebsite": "https://example.com",
            "createdDate": "2026-12-01T10:00:00Z",
            "keySkills": ["Python", "SQL"],
            "consultant": False,
        }
    )

    assert mapped["job_id"] == "456"
    assert mapped["job_url"].endswith("/456")
    assert mapped["naukri_company_id"] == 123
    assert mapped["company_domain"] == "example.com"
    assert mapped["posted_date"] == "2026-12-01T10:00:00Z"
    assert mapped["skills"] == "Python, SQL"


def test_leads_finder_rejects_actor_status_messages():
    assert not _is_lead_record(
        {
            "id": "1",
            "firstName": "You already have a run in progress. Wait for it to finish",
        }
    )


def test_leads_finder_accepts_real_contacts():
    assert _is_lead_record({"firstName": "Ada", "lastName": "Lovelace"})
    assert _is_lead_record({"email": "ada@example.com"})


def test_mindcase_round_range_matches_provider_string_contract():
    filters = MindcaseFundingInput(
        lastRoundFrom="Series A",
        lastRoundTo="Series C",
        minTotalRaised=100000,
    )

    assert filters.model_dump(exclude_none=True, exclude_unset=True) == {
        "minTotalRaised": 100000,
        "lastRoundFrom": "Series A",
        "lastRoundTo": "Series C",
    }


def test_mindcase_accepts_legacy_minimum_funding_field_name():
    filters = MindcaseFundingInput(minTotalRaisedUsd=500000)

    assert filters.minTotalRaised == 500000
