import sqlite3

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./bookstore.db"


def _enable_foreign_keys(connection: sqlite3.Connection, _connection_record: object):
    connection.execute("PRAGMA foreign_keys = ON").close()


def create_sqlite_engine(database_url: str) -> Engine:
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
        hide_parameters=False,
    )
    event.listen(engine, "connect", _enable_foreign_keys)
    return engine


engine = create_sqlite_engine(SQLALCHEMY_DATABASE_URL)

session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class DuplicateError(Exception):
    """The write violated a primary-key or unique constraint."""


class ForeignKeyError(Exception):
    """The write violated a foreign-key constraint."""


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        cause = exc.orig
        if isinstance(cause, sqlite3.IntegrityError):
            error_code = getattr(cause, "sqlite_errorcode", None)
            if error_code in (
                sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY,
                sqlite3.SQLITE_CONSTRAINT_UNIQUE,
            ):
                raise DuplicateError from exc
            if error_code == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
                raise ForeignKeyError from exc
        raise


def insert(db: Session, row: object) -> None:
    """Add a mapped row, commit all pending changes, and refresh the row."""
    db.add(row)
    _commit(db)
    db.refresh(row)


def update(db: Session, row: object) -> None:
    """Commit pending changes and refresh the updated row."""
    _commit(db)
    db.refresh(row)


def delete(db: Session, row: object) -> None:
    """Delete a mapped row and commit pending changes."""
    db.delete(row)
    _commit(db)


def get_db():
    db: Session = session()
    try:
        yield db
    finally:
        db.close()
