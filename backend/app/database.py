from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# DATABASE DIRECTORY
# The data directory is created automatically so the application can run
# from a clean clone without manual database setup.
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# SQLITE DATABASE URL
# SQLite keeps the project simple for local execution and technical review.
DATABASE_URL = "sqlite:///./data/app.db"

# SQLALCHEMY ENGINE
# check_same_thread=False is required when SQLite is used with FastAPI,
# because requests may be handled in different threads.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# DATABASE SESSION FACTORY
# Each request receives its own database session through the get_db dependency.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# BASE MODEL CLASS
# SQLAlchemy models inherit from this Base so tables can be created by metadata.
Base = declarative_base()


def get_db():
    """
    Provide a database session to FastAPI routes.

    The session is closed after the request finishes, even if an error occurs.
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()