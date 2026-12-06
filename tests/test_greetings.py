from fastapi.testclient import TestClient


def test_root_returns_city_greeting(client: TestClient):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Hello, FastAPI! How do you do? MUMBAI,DELHI,CHENNAI,"
    }
