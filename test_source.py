import asyncio
from app.database.db import AsyncSessionLocal
from app.clients import get_client_apify
from app.sources.linkedin import LinkedInSource

async def test_linkedin_source():
    async with AsyncSessionLocal() as db:
        try:
            client = await get_client_apify()
            source = LinkedInSource(db=db, client=client)
            result = await source.scrape({
                "jobs_titles": ["Software Engineer"],
                "location": "India",
                "jobs_entries": 10
            })
            print(f"Scraped {len(result)} jobs")
            return True
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = asyncio.run(test_linkedin_source())
