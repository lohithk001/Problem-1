
import asyncio
import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text

from app.db.session import engine


async def check_database():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))

            print("PostgreSQL connection successful!")
            print("Test query result:", result.scalar())

    except Exception as error:
        print("Database connection failed:")
        print(f"{type(error).__name__}: {error}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(check_database())
