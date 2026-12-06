from collections.abc import Iterator
from unittest.mock import create_autospec

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from db import get_db
from main import app


@pytest.fixture
def session() -> Session:
    """Keep API tests independent of the database."""
    return create_autospec(Session, instance=True)


@pytest.fixture
def client(session: Session, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    def get_test_db() -> Session:
        return session

    monkeypatch.setitem(app.dependency_overrides, get_db, get_test_db)
    test_client = TestClient(app)

    try:
        yield test_client
    finally:
        test_client.close()
