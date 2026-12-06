from fastapi.testclient import TestClient

import db
from models import Colleges


def test_add_new_college_persists_college(client: TestClient):
    college = {"id": 1, "name": "Engineering"}

    response = client.post("/colleges/add_new", json=college)

    assert response.status_code == 200
    assert response.json() == college
    with db.session() as session:
        saved = session.get(Colleges, college["id"])
        assert saved is not None
        assert saved.name == college["name"]


def test_add_new_college_rejects_duplicate_id(client: TestClient):
    college = {"id": 1, "name": "Engineering"}
    assert client.post("/colleges/add_new", json=college).status_code == 200

    response = client.post("/colleges/add_new", json={**college, "name": "Science"})

    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["type"] == "/problems/duplicate-record"
