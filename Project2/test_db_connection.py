
import asyncio

from sqlalchemy import text

from app.db.database import engine


async def main():
    try:
        async with engine.connect() as connection:

            result = await connection.execute(
                text("SELECT current_database(), current_user")
            )

            database_name, username = result.one()

            print("Database connected successfully!")
            print("Database:", database_name)
            print("User:", username)

    except Exception as error:
        print("Database connection failed!")
        print("Error:", type(error).__name__)
        print(str(error))

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
