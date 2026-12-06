from sqlalchemy.orm import Session

from db import insert
from models import Books
from schemas import Book


def add_book(b1: Book, db: Session) -> Book:
    book = Books(id=b1.id, title=b1.title, author=b1.author, publisher=b1.publisher)
    insert(db, book)
    return Book.model_validate(book)
