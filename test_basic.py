"""
Basic test to verify database connection works.
Run with: python test_basic.py
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Set test database URL (requires DATABASE_URL in .env)
os.environ.setdefault("DATABASE_URL", os.getenv("DATABASE_URL"))


async def test_db_connection():
    """Test that we can connect to the database."""
    print("Testing database connection...")
    from app.database.db import engine

    try:
        async with engine.connect() as conn:
            result = await conn.execute("SELECT 1")
            print("[PASS] Database connection successful")
            return True
    except Exception as e:
        print(f"[FAIL] Database connection failed: {e}")
        return False


async def main():
    """Run all basic tests."""
    print("Running basic tests...")
    if not os.getenv("DATABASE_URL"):
        print("[WARN] DATABASE_URL not set, skipping database test")
        print("Set DATABASE_URL in .env file to test database connection")
        return 0

    success = await test_db_connection()
    return 0 if success else 1


if __name__ == "__main__":
    import asyncio

    sys.exit(asyncio.run(main()))
