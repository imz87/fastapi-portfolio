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
