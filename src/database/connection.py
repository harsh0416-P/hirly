from getpass import getpass
from pathlib import Path
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env", encoding="utf-8-sig", interpolate=False)


def get_engine():
    password = os.getenv("HIRLY_DB_PASSWORD")

    if not password:
        password = getpass("Enter PostgreSQL password: ")

    url = URL.create(
        drivername="postgresql+psycopg",
        username="hirly_app",
        password=password,
        host="127.0.0.1",
        port=5432,
        database="hirly_db"
    )

    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5}
    )


def test_connection():
    engine = get_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()

            print("=" * 50)
            print("HIRLY - DATABASE CONNECTION SUCCESSFUL")
            print("=" * 50)
            print("Database:", result[0])
            print("User:", result[1])
            print("Status: Connected")

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_connection()
