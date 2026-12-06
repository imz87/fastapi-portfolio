from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from db import create_sqlite_engine
from models import Base, Colleges


@pytest.fixture
def db_session() -> Iterator[Session]:
    engine = create_sqlite_engine("sqlite://")
    try:
        Base.metadata.create_all(bind=engine)
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


@pytest.fixture
def college(db_session: Session) -> Colleges:
    college = Colleges(name="Engineering", code="ENG")
    db_session.add(college)
    db_session.commit()
    return college
