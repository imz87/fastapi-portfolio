from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from schemas.students import Student, StudentCreate, StudentUpdate
from services import students as student_service


@pytest.fixture
def student() -> Student:
    return Student(id=1, name="Ada", subjects=["Math"], college_code="ENG")


def test_create(client: TestClient, session: Session, student: Student):
    payload = {"name": student.name, "subjects": student.subjects, "college_id": 2}

    with patch.object(
        student_service, "add", autospec=True, return_value=student
    ) as add:
        response = client.post("/students", json=payload)

    assert response.status_code == 201
    assert response.json() == student.model_dump()
    add.assert_called_once_with(StudentCreate.model_validate(payload), session)


def test_list_all(client: TestClient, session: Session, student: Student):
    with patch.object(
        student_service, "list_all", autospec=True, return_value=[student]
    ) as list_all:
        response = client.get("/students")

    assert response.status_code == 200
    assert response.json() == [student.model_dump()]
    list_all.assert_called_once_with(session)


def test_get(client: TestClient, session: Session, student: Student):
    with patch.object(
        student_service, "get", autospec=True, return_value=student
    ) as get:
        response = client.get(f"/students/{student.id}")

    assert response.status_code == 200
    assert response.json() == student.model_dump()
    get.assert_called_once_with(student.id, session)


def test_update(client: TestClient, session: Session, student: Student):
    updated = student.model_copy(update={"college_code": "SCI"})
    payload = updated.model_dump(exclude={"id"})

    with patch.object(
        student_service, "update", autospec=True, return_value=updated
    ) as update:
        response = client.put(f"/students/{student.id}", json=payload)

    assert response.status_code == 200
    assert response.json() == updated.model_dump()
    update.assert_called_once_with(
        student.id, StudentUpdate.model_validate(payload), session
    )


def test_delete(client: TestClient, session: Session):
    with patch.object(
        student_service, "delete", autospec=True, return_value=None
    ) as delete:
        response = client.delete("/students/1")

    assert response.status_code == 204
    assert response.content == b""
    delete.assert_called_once_with(1, session)
