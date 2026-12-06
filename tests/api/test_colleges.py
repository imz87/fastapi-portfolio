from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from schemas.colleges import CollegeCreate, CollegeRead, CollegeUpdate
from services import colleges as college_service


@pytest.fixture
def college() -> CollegeRead:
    return CollegeRead(id=1, name="Engineering", code="ENG")


def test_create_college(client: TestClient, session: Session, college: CollegeRead):
    payload = college.model_dump(exclude={"id"})

    with patch.object(
        college_service, "add_college", autospec=True, return_value=college
    ) as add:
        response = client.post("/colleges", json=payload)

    assert response.status_code == 201
    assert response.json() == college.model_dump()
    add.assert_called_once_with(CollegeCreate.model_validate(payload), session)


def test_list_colleges(client: TestClient, session: Session, college: CollegeRead):
    with patch.object(
        college_service, "list_colleges", autospec=True, return_value=[college]
    ) as list_colleges:
        response = client.get("/colleges")

    assert response.status_code == 200
    assert response.json() == [{"id": 1, "name": "Engineering", "code": "ENG"}]
    list_colleges.assert_called_once_with(session)


def test_get_college(client: TestClient, session: Session, college: CollegeRead):
    with patch.object(
        college_service, "get_college", autospec=True, return_value=college
    ) as get:
        response = client.get(f"/colleges/{college.code}")

    assert response.status_code == 200
    assert response.json() == college.model_dump()
    get.assert_called_once_with(college.code, session)


def test_update_college(client: TestClient, session: Session, college: CollegeRead):
    updated = college.model_copy(update={"name": "School of Engineering"})
    payload = {"name": updated.name}

    with patch.object(
        college_service, "update_college", autospec=True, return_value=updated
    ) as update:
        response = client.put(f"/colleges/{college.code}", json=payload)

    assert response.status_code == 200
    assert response.json() == updated.model_dump()
    update.assert_called_once_with(
        college.code, CollegeUpdate.model_validate(payload), session
    )


def test_delete_college(client: TestClient, session: Session):
    with patch.object(
        college_service, "delete_college", autospec=True, return_value=None
    ) as delete:
        response = client.delete("/colleges/ENG")

    assert response.status_code == 204
    assert response.content == b""
    delete.assert_called_once_with("ENG", session)
