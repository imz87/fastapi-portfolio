from fastapi.testclient import TestClient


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
