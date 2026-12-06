from fastapi import APIRouter

from schemas import Book

router = APIRouter()

data = []


@router.post("/book")
def add_book(book: Book):
    data.append(book.model_dump())
    return data
