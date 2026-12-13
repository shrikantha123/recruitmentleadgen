"""
Comprehensive test script for all API endpoints with real data.
"""
import asyncio
import httpx
import json
from datetime import date

BASE_URL = "http://localhost:8000"

async def test_health():
    """Test health endpoint."""
    print("\n=== Testing Health Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/health", timeout=10.0)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            return False

async def test_root():
    """Test root endpoint."""
    print("\n=== Testing Root Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/", timeout=10.0)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            return False

async def test_linkedin():
    """Test LinkedIn scraping endpoint."""
    print("\n=== Testing LinkedIn Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            payload = {
                "jobs_titles": ["Software Engineer"],
                "location": "India",
                "jobs_entries": 10
            }
            response = await client.post(
                f"{BASE_URL}/linkedin/scrape-jobs",
                json=payload,
                timeout=120.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data)} jobs")
                if data:
                    print(f"Sample job: {json.dumps(data[0], indent=2)}")
            else:
                print(f"Response: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_naukri():
    """Test Naukri scraping endpoint."""
    print("\n=== Testing Naukri Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            payload = {
                "keyword": "Python Developer",
                "location": "Bangalore",
                "maxItems": 5
            }
            response = await client.post(
                f"{BASE_URL}/naukri/scrape-jobs",
                json=payload,
                timeout=120.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data)} jobs")
                if data:
                    print(f"Sample job: {json.dumps(data[0], indent=2)}")
            else:
                print(f"Response: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_mindcase_funding():
    """Test Mindcase funding companies endpoint."""
    print("\n=== Testing Mindcase Funding Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            payload = {
                "country": "India",
                "limit": 3
            }
            response = await client.post(
                f"{BASE_URL}/mindcase/funding-companies",
                json=payload,
                timeout=60.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data)} companies")
                if data:
                    print(f"Sample company: {json.dumps(data[0], indent=2)}")
            else:
                print(f"Response: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_mindcase_founders():
    """Test Mindcase founders endpoint."""
    print("\n=== Testing Mindcase Founders Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            # First get some company IDs from funding
            funding_payload = {
                "country": "India",
                "limit": 2
            }
            funding_response = await client.post(
                f"{BASE_URL}/mindcase/funding-companies",
                json=funding_payload,
                timeout=60.0
            )

            if funding_response.status_code == 200:
                companies = funding_response.json()
                if companies:
                    # The API returns companyId field, not mindcase_company_id
                    company_ids = [c.get("companyId") for c in companies if c.get("companyId")]
                    if company_ids:
                        payload = {
                            "companyIds": company_ids[:1],  # Test with 1 company
                            "limit": 5
                        }
                        response = await client.post(
                            f"{BASE_URL}/mindcase/founders",
                            json=payload,
                            timeout=60.0
                        )
                        print(f"Status: {response.status_code}")
                        if response.status_code == 200:
                            data = response.json()
                            print(f"Found {len(data)} founders")
                            if data:
                                print(f"Sample founder: {json.dumps(data[0], indent=2)}")
                        else:
                            print(f"Response: {response.text}")
                        return response.status_code == 200
            print("Could not get company IDs to test founders endpoint")
            return False
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_leads_finder():
    """Test Leads Finder endpoint."""
    print("\n=== Testing Leads Finder Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            payload = {
                "country": ["India"],
                "industry": ["Software"],
                "limit": 5
            }
            response = await client.post(
                f"{BASE_URL}/leads-finder/find-leads",
                json=payload,
                timeout=120.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data)} leads")
                if data:
                    print(f"Sample lead: {json.dumps(data[0], indent=2)}")
            else:
                print(f"Response: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_pipeline_run():
    """Test pipeline run endpoint."""
    print("\n=== Testing Pipeline Run Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            payload = {
                "linkedin": {
                    "jobs_titles": ["Data Scientist"],
                    "location": "India",
                    "jobs_entries": 10
                },
                "naukri": {
                    "keyword": "Data Analyst",
                    "location": "Mumbai",
                    "maxItems": 5
                }
            }
            response = await client.post(
                f"{BASE_URL}/pipeline/run",
                json=payload,
                timeout=300.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Pipeline run ID: {data.get('pipeline_run_id')}")
                print(f"Status: {data.get('status')}")
                print(f"Stages: {len(data.get('stages', []))}")
                for stage in data.get('stages', []):
                    print(f"  - {stage['stage']}: {stage['status']} ({stage.get('row_count', 0)} rows)")
                print(f"LinkedIn jobs: {len(data.get('linkedin_jobs', []))}")
                print(f"Naukri jobs: {len(data.get('naukri_jobs', []))}")
            else:
                print(f"Response: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_pipeline_latest():
    """Test pipeline latest endpoint."""
    print("\n=== Testing Pipeline Latest Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{BASE_URL}/pipeline/latest",
                timeout=30.0
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Pipeline run ID: {data.get('pipeline_run_id')}")
                print(f"Date: {data.get('date')}")
                print(f"Status: {data.get('status')}")
                print(f"Companies: {len(data.get('companies', []))}")
                print(f"Stages: {len(data.get('stages', []))}")
                print(f"LinkedIn jobs: {len(data.get('linkedin_jobs', []))}")
                print(f"Naukri jobs: {len(data.get('naukri_jobs', []))}")
                print(f"Mindcase companies: {len(data.get('mindcase_companies', []))}")
                print(f"Mindcase founders: {len(data.get('mindcase_founders', []))}")
                print(f"Leads: {len(data.get('leads', []))}")
            else:
                print(f"Response: {response.text}")
            return response.status_code == 200
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def test_update_lead_contacted():
    """Test update lead contacted status endpoint."""
    print("\n=== Testing Update Lead Contacted Endpoint ===")
    async with httpx.AsyncClient() as client:
        try:
            # First get a lead ID from the latest pipeline
            latest_response = await client.get(f"{BASE_URL}/pipeline/latest", timeout=30.0)
            if latest_response.status_code == 200:
                data = latest_response.json()
                leads = data.get('leads', [])
                if leads:
                    lead_id = leads[0].get('id')
                    if lead_id:
                        payload = {"contacted": True}
                        response = await client.patch(
                            f"{BASE_URL}/leads-finder/{lead_id}/contacted",
                            json=payload,
                            timeout=30.0
                        )
                        print(f"Status: {response.status_code}")
                        print(f"Response: {response.json()}")
                        return response.status_code == 200
            print("No leads found to test update endpoint")
            return False
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False

async def main():
    """Run all tests."""
    print("=" * 60)
    print("Starting Comprehensive API Endpoint Testing")
    print("=" * 60)
    
    results = {
        "Health": await test_health(),
        "Root": await test_root(),
        "LinkedIn": await test_linkedin(),
        "Naukri": await test_naukri(),
        "Mindcase Funding": await test_mindcase_funding(),
        "Mindcase Founders": await test_mindcase_founders(),
        "Leads Finder": await test_leads_finder(),
        "Pipeline Run": await test_pipeline_run(),
        "Pipeline Latest": await test_pipeline_latest(),
        "Update Lead Contacted": await test_update_lead_contacted(),
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    for test_name, result in results.items():
        status = "[PASSED]" if result else "[FAILED]"
        print(f"{test_name}: {status}")
    
    passed = sum(results.values())
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    return all(results.values())

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
