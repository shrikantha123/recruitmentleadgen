import asyncio
from sqlalchemy import text
from app.database.db import engine

async def check_all_tables():
    async with engine.begin() as conn:
        # Get all tables
        result = await conn.execute(
            text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
        )
        tables = [row[0] for row in result]
        print("All tables in database:")
        for table in tables:
            print(f"  - {table}")
        print()
        
        # Check row counts for each table
        for table in tables:
            result = await conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            print(f"{table}: {count} rows")
        print()

if __name__ == "__main__":
    asyncio.run(check_all_tables())
