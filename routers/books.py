import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import services
from db import DuplicateError, get_db
from schemas import Book

logger = logging.getLogger(__name__)
router = APIRouter()

data = []


@router.post("/book")
def add_book(book: Book):
    logger.info("Received POST /book")
    data.append(book.model_dump())
    return data


@router.post(
    "/add_new",
    response_model=Book,
    responses={409: {"description": "Book ID or title already exists"}},
)
def add_book_to_db(b1: Book, db: Session = Depends(get_db)):
    logger.info("Received POST /add_new")
    try:
        return services.add_book(b1, db)
    except DuplicateError as exc:
        logger.info("Rejected POST /add_new: duplicate book ID or title")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with this ID or title already exists.",
        ) from exc
