from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import Book

router = APIRouter()

data = []


@router.post("/book")
def add_book(book: Book):
    data.append(book.model_dump())
    return data


@router.post("/add_new", response_model=Book)
def add_book_to_db(b1: Book, db: Session = Depends(get_db)):
    return services.add_book(b1, db)
