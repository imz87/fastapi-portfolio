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
    college = client.post(
        "/colleges/add_new", json={"name": "Engineering", "code": "ENG"}
    )
    assert college.status_code == 200
    student = {"name": "Ada", "subjects": ["Math"], "college_code": "ENG"}

    response = client.post("/students/add_new", json=student)

    assert response.status_code == 200
    student_id = response.json()["id"]
    assert isinstance(student_id, int)
    assert response.json() == {**student, "id": student_id}
    with db.session() as session:
        saved = session.get(Students, student_id)
        assert saved is not None
        assert saved.name == student["name"]
        assert saved.subjects == student["subjects"]
        assert saved.college_id == college.json()["id"]


def test_add_new_students_in_the_same_college_get_different_ids(client: TestClient):
    college = client.post(
        "/colleges/add_new", json={"name": "Engineering", "code": "ENG"}
    )
    assert college.status_code == 200

    first = client.post(
        "/students/add_new", json={"name": "Ada", "college_code": "ENG"}
    )
    second = client.post(
        "/students/add_new", json={"name": "Sam", "college_code": "ENG"}
    )

    assert first.status_code == second.status_code == 200
    assert first.json()["id"] != second.json()["id"]


def test_add_new_student_rejects_unknown_college_code(client: TestClient):
    response = client.post(
        "/students/add_new", json={"name": "Ada", "college_code": "UNKNOWN"}
    )

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["type"] == "/problems/unknown-college-code"


def test_add_new_student_requires_college_code(client: TestClient):
    response = client.post("/students/add_new", json={"name": "Ada"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "college_code"]
