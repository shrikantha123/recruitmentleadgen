"""
Database initialization helper.
"""

from sqlalchemy import text

from app.database.base import Base
from app.database.db import engine
import app.models  # noqa: F401 - ensure all models are registered


async def create_tables() -> None:
    """Create missing tables and safely upgrade the prior PostgreSQL schema."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await _upgrade_existing_schema(conn)


async def _upgrade_existing_schema(conn) -> None:
    """Add fields expected by the current models without discarding legacy data."""
    additions = (
        "ALTER TABLE pipeline_runs ADD COLUMN IF NOT EXISTS error_message TEXT",
        "ALTER TABLE mindcase_founders ADD COLUMN IF NOT EXISTS mindcase_company_id VARCHAR(128)",
        "ALTER TABLE mindcase_founders ADD COLUMN IF NOT EXISTS name VARCHAR(255)",
        "ALTER TABLE mindcase_founders ADD COLUMN IF NOT EXISTS role VARCHAR(255)",
        "ALTER TABLE mindcase_founders ADD COLUMN IF NOT EXISTS email VARCHAR(255)",
        "ALTER TABLE naukri_jobs ADD COLUMN IF NOT EXISTS posted_date VARCHAR(128)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS source_company_id VARCHAR(255)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS company_name VARCHAR(255)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS company_domain VARCHAR(255)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS phone VARCHAR(64)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS state VARCHAR(128)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS industry VARCHAR(255)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS employee_size VARCHAR(128)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS company_total_funding VARCHAR(128)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS score INTEGER",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS qualified BOOLEAN",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS reject_reason VARCHAR(512)",
        "ALTER TABLE enriched_leads ADD COLUMN IF NOT EXISTS contacted BOOLEAN NOT NULL DEFAULT FALSE",
    )
    for statement in additions:
        await conn.execute(text(statement))

    await conn.execute(
        text(
            "UPDATE mindcase_founders AS f "
            "SET mindcase_company_id = c.mindcase_company_id "
            "FROM mindcase_companies AS c "
            "WHERE f.mindcase_company_pk = c.id "
            "AND f.mindcase_company_id IS NULL"
        )
    )
    await conn.execute(
        text(
            "UPDATE mindcase_founders "
            "SET name = full_name "
            "WHERE name IS NULL"
        )
    )
    await conn.execute(
        text(
            "UPDATE naukri_jobs "
            "SET posted_date = posted_at::text "
            "WHERE posted_date IS NULL AND posted_at IS NOT NULL"
        )
    )
    await conn.execute(
        text(
            "UPDATE enriched_leads AS l "
            "SET company_name = COALESCE(l.company_name, c.name), "
            "company_domain = COALESCE(l.company_domain, c.domain) "
            "FROM companies AS c "
            "WHERE l.company_id = c.id"
        )
    )
    await conn.execute(
        text("ALTER TABLE mindcase_founders ALTER COLUMN mindcase_company_id SET NOT NULL")
    )
    await conn.execute(
        text("ALTER TABLE enriched_leads ALTER COLUMN company_id DROP NOT NULL")
    )
    await conn.execute(
        text("ALTER TABLE enriched_leads ALTER COLUMN contacted SET DEFAULT FALSE")
    )
    await conn.execute(
        text(
            "ALTER TABLE enriched_leads ALTER COLUMN source "
            "SET DEFAULT 'leads_finder'"
        )
    )

    conversions = (
        ("linkedin_jobs", "posted_date", "character varying", "VARCHAR(128)"),
        ("linkedin_jobs", "posted_date", "date", "VARCHAR(128)"),
        ("naukri_jobs", "posted_at", "character varying", "VARCHAR(128)"),
    )
    for table, column, expected_type, target_type in conversions:
        result = await conn.execute(
            text(
                "SELECT data_type FROM information_schema.columns "
                "WHERE table_schema = current_schema() "
                "AND table_name = :table AND column_name = :column"
            ),
            {"table": table, "column": column},
        )
        current_type = result.scalar_one_or_none()
        if current_type and current_type != expected_type:
            await conn.execute(
                text(
                    f"ALTER TABLE {table} ALTER COLUMN {column} "
                    f"TYPE {target_type} USING {column}::text"
                )
            )

    await conn.execute(
        text(
            "UPDATE linkedin_jobs SET "
            "job_id = COALESCE(NULLIF(job_id, ''), raw->>'job_id', raw->>'jobId', ''), "
            "title = COALESCE(title, raw->>'job_title', raw->>'title'), "
            "job_url = COALESCE(job_url, raw->>'job_url', raw->>'jobUrl', raw->>'url'), "
            "company_name = COALESCE(company_name, raw->>'company_name', raw->>'companyName'), "
            "company_url = COALESCE(company_url, raw->>'company_url', raw->>'companyUrl'), "
            "company_website = COALESCE(company_website, raw->>'company_website', raw->>'companyWebsite'), "
            "location = COALESCE(location, raw->>'location'), "
            "posted_date = COALESCE(posted_date, raw->>'posted_date', raw->>'postedDate', raw->>'time_posted'), "
            "poster_name = COALESCE(poster_name, raw->>'job_poster_name', raw->>'poster_name'), "
            "poster_profile_url = COALESCE(poster_profile_url, raw->>'job_poster_profile_url', raw->>'poster_profile_url'), "
            "contact_email = COALESCE(contact_email, raw->>'contact_email') "
            "WHERE job_id = '' OR title IS NULL OR company_name IS NULL"
        )
    )
    await conn.execute(
        text(
            "UPDATE naukri_jobs SET "
            "job_id = COALESCE(NULLIF(job_id, ''), raw->>'jobId', raw->>'job_id', ''), "
            "title = COALESCE(title, raw->>'title', raw->>'jobTitle'), "
            "job_url = COALESCE(job_url, raw->>'portalUrl', raw->>'jobUrl', raw->>'url'), "
            "company_name = COALESCE(company_name, raw->>'companyName', raw->>'company_name'), "
            "company_website = COALESCE(company_website, raw->>'companyWebsite', raw->>'companyWebsiteUrl'), "
            "location = COALESCE(location, raw->>'location'), "
            "posted_date = COALESCE(posted_date, raw->>'createdDate', raw->>'postedDate', raw->>'postedAt'), "
            "posted_at = COALESCE(posted_at, raw->>'createdDate', raw->>'postedAt', raw->>'postedDate') "
            "WHERE title IS NULL OR job_url IS NULL OR posted_date IS NULL"
        )
    )
