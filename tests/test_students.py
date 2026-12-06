from fastapi.testclient import TestClient

import db
from models import Students


def test_create_student_echoes_the_student(client: TestClient):
    student = {"id": 1, "name": "Ada", "subjects": ["Math"]}

    response = client.post("/students/", json=student)

    assert response.status_code == 200
    assert response.json() == student


def test_create_student_rejects_missing_id(client: TestClient):
    response = client.post("/students/", json={"name": "Ada"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "id"]


def test_student_details_include_college_and_age(client: TestClient):
    student = {"id": 1, "name": "Ada", "subjects": ["Math"]}

    response = client.post("/students2/Lab", params={"age": 21}, json=student)

    assert response.status_code == 200
    assert response.json() == {"college": "Lab", "age": 21, **student}


def test_add_new_student_persists_student(client: TestClient):
    student = {"id": 1, "name": "Ada", "subjects": ["Math"]}

    response = client.post("/students/add_new", json=student)

    assert response.status_code == 200
    assert response.json() == student
    with db.session() as session:
        saved = session.get(Students, student["id"])
        assert saved is not None
        assert saved.name == student["name"]
        assert saved.subjects == student["subjects"]


def test_add_new_student_rejects_duplicate_id(client: TestClient):
    student = {"id": 1, "name": "Ada"}
    assert client.post("/students/add_new", json=student).status_code == 200

    response = client.post("/students/add_new", json={**student, "name": "Sam"})

    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["type"] == "/problems/duplicate-record"
