import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from db import get_db
from schemas.colleges import College, CollegeCreate, CollegeUpdate
from schemas.errors import (
    DUPLICATE_RECORD_RESPONSE,
    NOT_FOUND_RESPONSE,
    PROBLEM_DETAILS_CONTENT,
)
from services import colleges as college_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/colleges", tags=["colleges"])


@router.get("", name="list_colleges", response_model=list[College])
def list_all(db: Annotated[Session, Depends(get_db)]) -> list[College]:
    logger.info("List colleges")
    return college_service.list_all(db)


@router.post(
    "",
    name="create_college",
    response_model=College,
    status_code=status.HTTP_201_CREATED,
    responses={409: DUPLICATE_RECORD_RESPONSE},
)
def create(college: CollegeCreate, db: Annotated[Session, Depends(get_db)]) -> College:
    logger.info("Create college")
    return college_service.add(college, db)


@router.get(
    "/{code}",
    name="get_college",
    response_model=College,
    responses={404: NOT_FOUND_RESPONSE},
)
def get(code: str, db: Annotated[Session, Depends(get_db)]) -> College:
    logger.info("Read college")
    return college_service.get(code, db)


@router.put(
    "/{code}",
    name="update_college",
    response_model=College,
    responses={404: NOT_FOUND_RESPONSE},
)
def update(
    code: str, college: CollegeUpdate, db: Annotated[Session, Depends(get_db)]
) -> College:
    logger.info("Update college")
    return college_service.update(code, college, db)


@router.delete(
    "/{code}",
    name="delete_college",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses={
        404: NOT_FOUND_RESPONSE,
        409: {
            "description": "The college still has students",
            "content": PROBLEM_DETAILS_CONTENT,
        },
    },
)
def delete(code: str, db: Annotated[Session, Depends(get_db)]) -> None:
    logger.info("Delete college")
    college_service.delete(code, db)
