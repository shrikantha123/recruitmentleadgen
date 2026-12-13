import asyncio
import sys
from app.database.db import AsyncSessionLocal
from app.models.linkedin_job_schema import LinkedinJob
from sqlalchemy import select

async def test_db_query():
    async with AsyncSessionLocal() as session:
        try:
            result = await session.execute(select(LinkedinJob))
            jobs = result.scalars().all()
            print(f"Found {len(jobs)} jobs")
            return True
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = asyncio.run(test_db_query())
    sys.exit(0 if success else 1)
