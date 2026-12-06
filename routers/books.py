import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import PROBLEM_JSON_MEDIA_TYPE, Book, ProblemDetails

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
    responses={
        409: {
            "description": "Book ID or title already exists",
            "content": {
                PROBLEM_JSON_MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()}
            },
        }
    },
)
def add_book_to_db(b1: Book, db: Session = Depends(get_db)):
    logger.info("Received POST /add_new")
    return services.add_book(b1, db)
