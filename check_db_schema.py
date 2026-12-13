import asyncio
from sqlalchemy import text
from app.database.db import engine

async def check_schema():
    async with engine.begin() as conn:
        for table in ["pipeline_runs", "stage_runs"]:
            result = await conn.execute(
                text(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table}' ORDER BY ordinal_position")
            )
            print(f"{table} columns:")
            for row in result:
                print(f"  {row[0]}: {row[1]}")
            print()

if __name__ == "__main__":
    asyncio.run(check_schema())
