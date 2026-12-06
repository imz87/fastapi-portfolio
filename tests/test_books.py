import pytest
from fastapi.testclient import TestClient
from pytest import MonkeyPatch

import db
from models import Books
from routers import books


def test_adding_books_returns_all_books_in_insertion_order(
    client: TestClient, monkeypatch: MonkeyPatch
):
    monkeypatch.setattr(books, "data", [])
    first = {"id": 1, "title": "First", "author": "Ada", "publisher": "Press"}
    second = {"id": 2, "title": "Second", "author": "Ada", "publisher": "Press"}

    first_response = client.post("/book", json=first)
    second_response = client.post("/book", json=second)

    assert first_response.status_code == 200
    assert first_response.json() == [first]
    assert second_response.status_code == 200
    assert second_response.json() == [first, second]


def test_add_new_persists_book_in_fresh_database(client: TestClient):
    book = {"id": 1, "title": "First", "author": "Ada", "publisher": "Press"}

    response = client.post("/add_new", json=book)

    assert response.status_code == 200
    assert response.json() == book
    with db.session() as session:
        saved_book = session.get(Books, book["id"])
        assert saved_book is not None
        assert saved_book.title == book["title"]


@pytest.mark.parametrize(
    ("duplicate_id", "duplicate_title"),
    [(1, "Second"), (2, "First")],
    ids=["duplicate-id", "duplicate-title"],
)
def test_add_new_rejects_duplicate_book(
    client: TestClient, duplicate_id: int, duplicate_title: str
):
    book = {"id": 1, "title": "First", "author": "Ada", "publisher": "Press"}
    assert client.post("/add_new", json=book).status_code == 200

    duplicate = {**book, "id": duplicate_id, "title": duplicate_title}
    response = client.post("/add_new", json=duplicate)

    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json() == {
        "type": "/problems/duplicate-record",
        "title": "Duplicate record",
        "status": 409,
        "detail": "A record with the same unique value already exists.",
    }


def test_openapi_documents_duplicate_book_as_problem_details(client: TestClient):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    conflict = response.json()["paths"]["/add_new"]["post"]["responses"]["409"]
    assert set(conflict["content"]) == {"application/problem+json"}
    schema = conflict["content"]["application/problem+json"]["schema"]
    assert set(schema["required"]) == {"type", "title", "status", "detail"}
