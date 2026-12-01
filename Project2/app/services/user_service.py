
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.repositories import user_repository
from app.schemas.user import UserCreate


class UserAlreadyExistsError(Exception):
    pass


async def register_user(
    db: AsyncSession,
    user_data: UserCreate
):
    email = str(user_data.email).lower()

    existing_user = await user_repository.get_user_by_email(
        db,
        email
    )

    if existing_user is not None:
        raise UserAlreadyExistsError()

    hashed_password = await run_in_threadpool(
        hash_password,
        user_data.password
    )

    try:
        return await user_repository.create_user(
            db=db,
            full_name=user_data.full_name,
            email=email,
            hashed_password=hashed_password
        )

    except IntegrityError:
        raise UserAlreadyExistsError()
