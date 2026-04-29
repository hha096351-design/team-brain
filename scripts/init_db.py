import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.database import init_db
from loguru import logger


async def main():
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized successfully!")


if __name__ == "__main__":
    asyncio.run(main())
