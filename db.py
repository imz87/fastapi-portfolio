import sqlite3

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./bookstore.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class DuplicateError(Exception):
    """The write violated a primary-key or unique constraint."""


def _insert(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        cause = exc.orig
        if isinstance(cause, sqlite3.IntegrityError) and getattr(
            cause, "sqlite_errorcode", None
        ) in (sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY, sqlite3.SQLITE_CONSTRAINT_UNIQUE):
            raise DuplicateError from exc
        raise


def insert(db: Session, row: object) -> None:
    """Add a mapped row, commit all pending changes, and refresh the row."""
    db.add(row)
    _insert(db)
    db.refresh(row)


def get_db():
    db: Session = session()
    try:
        yield db
    finally:
        db.close()
