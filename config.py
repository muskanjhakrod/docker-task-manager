import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Load environment variables from the .env file (if it exists) into os.environ.
# When running in Docker later, environment variables can be passed directly by Docker
# without needing a .env file inside the container.
load_dotenv()


def build_database_uri() -> str:
    """
    Build the PostgreSQL connection URI from environment variables.

    Supports either:
    1. A full DATABASE_URL environment variable, OR
    2. Separate DB_HOST, DB_PORT, DB_NAME, DB_USER, and DB_PASSWORD variables.

    Notice we never hardcode 'localhost' or credentials in Python code so the app
    can seamlessly connect to any local, remote, or containerized PostgreSQL server.
    """
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")

    # Check that all required database settings are provided
    missing_vars = [
        name
        for name, value in [
            ("DB_HOST", db_host),
            ("DB_NAME", db_name),
            ("DB_USER", db_user),
            ("DB_PASSWORD", db_password),
        ]
        if not value
    ]
    if missing_vars:
        raise RuntimeError(
            "Missing required database environment variables: "
            f"{', '.join(missing_vars)}. "
            "Copy .env.example to .env and fill in your PostgreSQL credentials."
        )

    # URL-encode user and password in case they contain special characters like '@', '#', or ':'
    encoded_user = quote_plus(db_user)
    encoded_password = quote_plus(db_password)

    return f"postgresql+psycopg2://{encoded_user}:{encoded_password}@{db_host}:{db_port}/{db_name}"


class Config:
    """Central Flask configuration class."""

    # Secret key used by Flask to sign session cookies (needed for flash messages)
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    # SQLAlchemy database connection string pointing to PostgreSQL
    SQLALCHEMY_DATABASE_URI = build_database_uri()

    # Disable Flask-SQLAlchemy event tracking to save memory and avoid deprecation warnings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
