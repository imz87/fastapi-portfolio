from fastapi.testclient import TestClient


def test_root_returns_city_greeting(client: TestClient):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Hello, FastAPI! How do you do? MUMBAI,DELHI,CHENNAI,"
    }


def test_hello_accepts_valid_path_and_query_parameters(client: TestClient):
    response = client.get("/hello/Ada/21", params={"percent": 50})

    assert response.status_code == 200
    assert response.json()["name"] == "Ada"
    assert response.json()["age"] == 21


def test_hello_rejects_percentage_above_100(client: TestClient):
    response = client.get("/hello/Ada/21", params={"percent": 101})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "percent"]


def test_hello1_returns_name_and_age_from_path(client: TestClient):
    response = client.get("/hello1/Ada/21")

    assert response.status_code == 200
    assert response.json() == {"name": "Ada", "age": 21}


def test_hello_body_returns_name_and_age_from_query(client: TestClient):
    response = client.get("/hello-body", params={"name": "Ada", "age": 21})

    assert response.status_code == 200
    assert response.json() == {"name": "Ada", "age": 21}


def test_hello_man_returns_name_from_path(client: TestClient):
    response = client.get("/hello-man/Ada")

    assert response.status_code == 200
    assert response.json() == {"name": "Ada"}


def test_hello_man_rejects_short_names(client: TestClient):
    response = client.get("/hello-man/Al")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "name"]
