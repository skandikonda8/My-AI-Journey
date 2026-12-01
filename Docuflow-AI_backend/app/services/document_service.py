
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.repositories import document_repository


# Retrieve all documents
async def get_documents(
    db: AsyncSession
) -> list[Document]:

    return await document_repository.get_all_documents(db)


# Retrieve a document by ID
async def get_document_by_id(
    db: AsyncSession,
    document_id: int
) -> Document | None:

    return await document_repository.get_document_by_id(
        db,
        document_id
    )


# Create a new document record
async def create_document(
    db: AsyncSession,
    filename: str
) -> Document:

    return await document_repository.create_document(
        db,
        filename
    )
