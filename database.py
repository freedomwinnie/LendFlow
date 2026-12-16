from sqlalchemy import create_engine, text
from settings import DATABASE_URL

engine = create_engine(DATABASE_URL)


def check_connection() -> int:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return result.scalar_one()


if __name__ == "__main__":
    print(check_connection())
