
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document


# 1. Retrieve all documents
async def get_all_documents(
    db: AsyncSession
) -> list[Document]:

    result = await db.execute(
        select(Document).order_by(Document.id)
    )

    return list(result.scalars().all())


# 2. Retrieve one document by ID
async def get_document_by_id(
    db: AsyncSession,
    document_id: int
) -> Document | None:

    return await db.get(Document, document_id)


# 3. Create a document record
async def create_document(
    db: AsyncSession,
    filename: str
) -> Document:

    document = Document(
        filename=filename,
        status="pending"
    )

    db.add(document)

    await db.commit()
    await db.refresh(document)

    return document
