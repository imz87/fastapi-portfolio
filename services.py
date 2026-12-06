from sqlalchemy.orm import Session

from models import Books
from schemas import Book


def add_book(b1: Book, db: Session) -> Book:
    bk = Books(id=b1.id, title=b1.title, author=b1.author, publisher=b1.publisher)
    db.add(bk)
    db.commit()
    db.refresh(bk)
    return Books(**b1.model_dump())
