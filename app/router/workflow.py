"""
Router for pipeline workflow endpoints.
"""

from datetime import date as Date, datetime, time, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import (
    get_leads_finder_source,
    get_linkedin_source,
    get_mindcase_source,
    get_naukri_source,
)
from app.models.company_schema import Company
from app.models.enriched_lead_schema import EnrichedLead
from app.models.linkedin_job_schema import LinkedinJob
from app.models.mindcase_company_schema import MindcaseCompany
from app.models.mindcase_founder_schema import MindcaseFounder
from app.models.naukri_job_schema import NaukriJob
from app.models.pipeline_run_schema import PipelineRun
from app.models.stage_run_schema import StageRun
from app.schemas.workflow import WorkflowRunInput
from app.sources.leads_finder import LeadsFinderSource
from app.sources.linkedin import LinkedInSource
from app.sources.mindcase import MindcaseSource
from app.sources.naukri import NaukriSource

router = APIRouter(prefix="/pipeline", tags=["Pipeline"])


@router.post("/run", response_model=Dict[str, Any])
async def run_pipeline(
    payload: WorkflowRunInput,
    db: AsyncSession = Depends(get_db),
    linkedin_source: LinkedInSource = Depends(get_linkedin_source),
    naukri_source: NaukriSource = Depends(get_naukri_source),
    mindcase_source: MindcaseSource = Depends(get_mindcase_source),
    leads_finder_source: LeadsFinderSource = Depends(get_leads_finder_source),
):
    """Run the recruitment pipeline with independent stages."""
    requested_stages = []
    if payload.linkedin:
        requested_stages.append((
            "linkedin",
            lambda: scrape_and_save(
                linkedin_source,
                payload.linkedin.model_dump(exclude_none=True),
            ),
        ))
    if payload.naukri:
        requested_stages.append((
            "naukri",
            lambda: scrape_and_save(
                naukri_source,
                payload.naukri.model_dump(exclude_none=True),
            ),
        ))
    if payload.mindcase_funding:
        requested_stages.append((
            "mindcase_funding",
            lambda: scrape_and_save_funding(
                payload.mindcase_funding.model_dump(
                    exclude_none=True, exclude_unset=True
                )
            ),
        ))
    if payload.mindcase_founders:
        requested_stages.append((
            "mindcase_founders",
            lambda: scrape_and_save_founders(payload.mindcase_founders),
        ))
    if payload.leads_finder:
        requested_stages.append((
            "leads_finder",
            lambda: scrape_and_save_leads(
                payload.leads_finder.model_dump(exclude_none=True)
            ),
        ))
    if not requested_stages:
        raise HTTPException(status_code=422, detail="Select at least one pipeline source")

    run = PipelineRun(status="running")
    db.add(run)
    await db.flush()
    stage_results = []

    async def execute_stage(stage_name, operation):
        stage = StageRun(pipeline_run_id=run.id, stage=stage_name, status="running")
        db.add(stage)
        await db.flush()
        try:
            async with db.begin_nested():
                row_count = await operation()
            stage.status = "succeeded"
            stage.row_count = row_count
        except Exception as error:
            stage.status = "failed"
            stage.error = str(error)
        stage.finished_at = datetime.now(timezone.utc)
        await db.flush()
        stage_results.append(stage)

    async def scrape_and_save(source, input_data):
        items = await source.scrape(input_data)
        return await source.add(run.id, items)

    async def scrape_and_save_funding(input_data):
        items = await mindcase_source.scrape_companies(input_data)
        return await mindcase_source.add_companies(run.id, items)

    async def scrape_and_save_founders(input_data):
        company_refs = await mindcase_source.get_company_refs(run.id)
        company_ids = input_data.companyIds or [company_id for _, company_id in company_refs]
        if not company_ids:
            raise ValueError("Select Mindcase funding in this run before fetching founders")
        filters = input_data.model_dump(
            exclude_none=True, exclude_unset=True, exclude={"companyIds"}
        )
        items = await mindcase_source.scrape_founders(company_ids, filters)
        return await mindcase_source.add_founders(run.id, items)

    async def scrape_and_save_leads(input_data):
        items = await leads_finder_source.scrape(input_data)
        return await leads_finder_source.add(run.id, items)

    for stage_name, operation in requested_stages:
        await execute_stage(stage_name, operation)

    failed_stages = [stage for stage in stage_results if stage.status == "failed"]
    run.status = (
        "failed" if len(failed_stages) == len(stage_results)
        else "partial" if failed_stages
        else "succeeded"
    )
    run.finished_at = datetime.now(timezone.utc)
    await db.commit()

    async def serialize_rows(model):
        result = await db.execute(
            select(model).where(model.pipeline_run_id == run.id)
        )
        return [
            {
                column.name: getattr(row, column.name)
                for column in model.__table__.columns
            }
            for row in result.scalars().all()
        ]

    return {
        "pipeline_run_id": run.id,
        "run_id": run.id,
        "date": run.created_at.date().isoformat(),
        "status": run.status,
        "stages": [
            {
                "stage": stage.stage,
                "status": stage.status,
                "row_count": stage.row_count,
                "started_at": stage.started_at.isoformat() if stage.started_at else None,
                "finished_at": stage.finished_at.isoformat() if stage.finished_at else None,
                "error": stage.error,
            }
            for stage in stage_results
        ],
        "linkedin_jobs": await serialize_rows(LinkedinJob),
        "naukri_jobs": await serialize_rows(NaukriJob),
        "mindcase_companies": await serialize_rows(MindcaseCompany),
        "mindcase_founders": await serialize_rows(MindcaseFounder),
        "leads": await serialize_rows(EnrichedLead),
    }


@router.get("/latest", response_model=Dict[str, Any])
async def get_latest_pipeline(
    date: Optional[Date] = Query(default=None, description="Filter by date (YYYY-MM-DD), defaults to today"),
    db: AsyncSession = Depends(get_db),
):
    """Return pipeline runs and scraped data for the requested date (defaults to today)."""
    target_date = date or datetime.now(timezone.utc).date()
    start_of_day = datetime.combine(target_date, time.min, tzinfo=timezone.utc)
    start_of_next_day = start_of_day + timedelta(days=1)
    companies_res = await db.execute(
        select(Company).order_by(Company.id.desc()).limit(500)
    )
    companies = [
        {
            "id": company.id,
            "name": company.name,
            "domain": company.domain,
            "linkedin_url": company.linkedin_url,
            "job_count": company.job_count,
            "company_status": company.company_status,
            "total_raised_usd": company.total_raised_usd,
            "last_round_stage": company.last_round_stage,
            "enrichment_status": company.enrichment_status,
        }
        for company in companies_res.scalars().all()
    ]
    runs_res = await db.execute(
        select(PipelineRun)
        .where(
            PipelineRun.created_at >= start_of_day,
            PipelineRun.created_at < start_of_next_day,
        )
        .order_by(desc(PipelineRun.id))
    )
    runs = runs_res.scalars().all()
    if not runs:
        return {
            "pipeline_run_id": None,
            "date": target_date.isoformat(),
            "status": "idle",
            "companies": companies,
            "stages": [],
            "linkedin_jobs": [],
            "naukri_jobs": [],
            "mindcase_companies": [],
            "mindcase_founders": [],
            "leads": [],
        }

    run_ids = [r.id for r in runs]
    latest_run = runs[0]

    stages_res = await db.execute(
        select(StageRun).where(StageRun.pipeline_run_id.in_(run_ids))
    )
    stages = [
        {
            "stage": s.stage,
            "status": s.status,
            "row_count": s.row_count,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "finished_at": s.finished_at.isoformat() if s.finished_at else None,
            "error": s.error,
        }
        for s in stages_res.scalars().all()
    ]

    li_res = await db.execute(select(LinkedinJob).where(LinkedinJob.pipeline_run_id.in_(run_ids)))
    linkedin_jobs = [
        {
            "job_id": j.job_id,
            "title": j.title,
            "job_url": j.job_url,
            "company_name": j.company_name,
            "company_url": j.company_url,
            "company_website": j.company_website,
            "location": j.location,
            "posted_date": j.posted_date,
            "is_actively_hiring": j.is_actively_hiring,
            "poster_name": j.poster_name,
            "poster_profile_url": j.poster_profile_url,
            "contact_email": j.contact_email,
        }
        for j in li_res.scalars().all()
    ]

    nk_res = await db.execute(select(NaukriJob).where(NaukriJob.pipeline_run_id.in_(run_ids)))
    naukri_jobs = [
        {
            "job_id": j.job_id,
            "title": j.title,
            "job_url": j.job_url,
            "company_name": j.company_name,
            "company_website": j.company_website,
            "location": j.location,
            "posted_date": j.posted_date,
        }
        for j in nk_res.scalars().all()
    ]

    mc_res = await db.execute(select(MindcaseCompany).where(MindcaseCompany.pipeline_run_id.in_(run_ids)))
    mindcase_companies = [
        {
            "mindcase_company_id": c.mindcase_company_id,
            "name": c.name,
            "website": c.website,
            "linkedin_url": c.linkedin_url,
            "status": c.status,
            "sector": c.sector,
            "total_raised_usd": c.total_raised_usd,
            "last_round_stage": c.last_round_stage,
        }
        for c in mc_res.scalars().all()
    ]

    fd_res = await db.execute(select(MindcaseFounder).where(MindcaseFounder.pipeline_run_id.in_(run_ids)))
    mindcase_founders = [
        {
            "mindcase_company_id": f.mindcase_company_id,
            "name": f.name,
            "role": f.role,
            "linkedin_url": f.linkedin_url,
            "email": f.email,
            "still_at_company": f.still_at_company,
        }
        for f in fd_res.scalars().all()
    ]

    leads_res = await db.execute(select(EnrichedLead).where(EnrichedLead.pipeline_run_id.in_(run_ids)))
    leads = [
        {
            "id": l.id,
            "full_name": l.full_name,
            "job_title": l.job_title,
            "company_name": l.company_name,
            "company_domain": l.company_domain,
            "email": l.email,
            "email_status": l.email_status,
            "phone": l.phone,
            "linkedin_url": l.linkedin_url,
            "country": l.country,
            "state": l.state,
            "city": l.city,
            "industry": l.industry,
            "employee_size": l.employee_size,
            "contacted": l.contacted,
        }
        for l in leads_res.scalars().all()
    ]

    return {
        "pipeline_run_id": latest_run.id,
        "date": target_date.isoformat(),
        "status": latest_run.status,
        "companies": companies,
        "stages": stages,
        "linkedin_jobs": linkedin_jobs,
        "naukri_jobs": naukri_jobs,
        "mindcase_companies": mindcase_companies,
        "mindcase_founders": mindcase_founders,
        "leads": leads,
    }
