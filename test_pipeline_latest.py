import asyncio
from datetime import datetime, timezone
from sqlalchemy import func, desc, select
from app.database.db import AsyncSessionLocal
from app.models.pipeline_run_schema import PipelineRun

async def test_pipeline_latest():
    async with AsyncSessionLocal() as db:
        try:
            target_date = datetime.now(timezone.utc).date().isoformat()
            print(f"Target date: {target_date}")
            
            # Test the query used in the endpoint
            runs_res = await db.execute(
                select(PipelineRun)
                .where(func.date(PipelineRun.started_at) == target_date)
                .order_by(desc(PipelineRun.id))
            )
            runs = runs_res.scalars().all()
            print(f"Found {len(runs)} runs")
            
            return True
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = asyncio.run(test_pipeline_latest())
