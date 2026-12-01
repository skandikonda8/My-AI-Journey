
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
)
from app.services import document_service


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


# GET all documents
@router.get(
    "",
    response_model=list[DocumentResponse]
)
async def list_documents(
    db: AsyncSession = Depends(get_db)
):
    return await document_service.get_documents(db)


# POST a new document record
@router.post(
    "",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_document(
    data: DocumentCreate,
    db: AsyncSession = Depends(get_db)
):
    return await document_service.create_document(
        db,
        data.filename
    )


# GET one document by ID
@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
async def retrieve_document(
    document_id: int,
    db: AsyncSession = Depends(get_db)
):
    document = await document_service.get_document_by_id(
        db,
        document_id
    )

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    return document
