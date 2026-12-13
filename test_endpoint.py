import asyncio
import httpx

async def test_linkedin():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "http://localhost:8000/linkedin/scrape-jobs",
                json={"jobs_titles": ["Software Engineer"], "location": "India", "jobs_entries": 5},
                timeout=60.0
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_linkedin())
