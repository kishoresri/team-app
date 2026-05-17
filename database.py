# database.py — sets up the SQLite database connection and session factory.
# Everything that needs to talk to the database imports SessionLocal and Base from here.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# SQLite file stored in the project directory; no server required.
DATABASE_URL = "sqlite:///./team.db"

# connect_args is SQLite-specific: allows the same connection to be used
# across multiple threads (needed because FastAPI uses a thread pool).
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Each request gets its own session; SessionLocal is the factory that creates them.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency that yields a DB session and closes it when the request ends."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
