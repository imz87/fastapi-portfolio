from fastapi.testclient import TestClient

import db
from models import Colleges


def test_add_new_college_persists_college(client: TestClient):
    college = {"name": "Engineering", "code": "ENG"}

    response = client.post("/colleges/add_new", json=college)

    assert response.status_code == 200
    college_id = response.json()["id"]
    assert isinstance(college_id, int)
    assert response.json() == {**college, "id": college_id}
    with db.session() as session:
        saved = session.get(Colleges, college_id)
        assert saved is not None
        assert saved.name == college["name"]
        assert saved.code == college["code"]


def test_add_new_college_rejects_duplicate_code(client: TestClient):
    college = {"name": "Engineering", "code": "ENG"}
    assert client.post("/colleges/add_new", json=college).status_code == 200

    response = client.post("/colleges/add_new", json={**college, "name": "Science"})

    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json() == {
        "type": "/problems/duplicate-record",
        "title": "Duplicate record",
        "status": 409,
        "detail": "A record with the same unique value already exists.",
    }


def test_openapi_documents_duplicate_college_as_problem_details(client: TestClient):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    conflict = response.json()["paths"]["/colleges/add_new"]["post"]["responses"]["409"]
    assert set(conflict["content"]) == {"application/problem+json"}
    schema = conflict["content"]["application/problem+json"]["schema"]
    assert set(schema["required"]) == {"type", "title", "status", "detail"}


def test_list_colleges_returns_names_and_codes(client: TestClient):
    college = {"name": "Engineering", "code": "ENG"}
    assert client.post("/colleges/add_new", json=college).status_code == 200

    response = client.get("/colleges")

    assert response.status_code == 200
    assert response.json() == [college]
