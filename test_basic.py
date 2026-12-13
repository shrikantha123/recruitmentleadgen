"""
Basic test to verify the app starts and responds to health check.
Run with: python test_basic.py
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.main import app


async def test_health_check():
    """Test that the health endpoint returns a response."""
    print("Testing health endpoint...")
    from fastapi.testclient import TestClient

    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
    print("[PASS] Health check passed")


async def test_root_endpoint():
    """Test that the root endpoint returns API info."""
    print("Testing root endpoint...")
    from fastapi.testclient import TestClient

    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "endpoints" in data
    print("[PASS] Root endpoint passed")


async def main():
    """Run all basic tests."""
    print("Running basic tests...")
    try:
        await test_health_check()
        await test_root_endpoint()
        print("\n[PASS] All basic tests passed!")
        return 0
    except Exception as e:
        print(f"\n[FAIL] Test failed: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
