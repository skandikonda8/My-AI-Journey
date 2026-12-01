
import asyncio

from app.db.database import (
    AsyncSessionLocal,
    engine,
)
from app.services.document_service import get_documents


async def main():
    try:
        async with AsyncSessionLocal() as db:
            documents = await get_documents(db)

            print("Database query successful!")
            print("Total documents:", len(documents))

            for document in documents:
                print(
                    document.id,
                    document.filename,
                    document.status
                )

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
