import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from db import get_db
from schemas.colleges import CollegeCreate, CollegeRead, CollegeUpdate
from schemas.errors import (
    DUPLICATE_RECORD_RESPONSE,
    NOT_FOUND_RESPONSE,
    PROBLEM_DETAILS_CONTENT,
)
from services import colleges as college_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/colleges", tags=["colleges"])


@router.get("", response_model=list[CollegeRead])
def list_colleges(db: Annotated[Session, Depends(get_db)]) -> list[CollegeRead]:
    logger.info("List colleges")
    return college_service.list_colleges(db)


@router.post(
    "",
    response_model=CollegeRead,
    status_code=status.HTTP_201_CREATED,
    responses={409: DUPLICATE_RECORD_RESPONSE},
)
def create_college(
    college: CollegeCreate, db: Annotated[Session, Depends(get_db)]
) -> CollegeRead:
    logger.info("Create college")
    return college_service.add_college(college, db)


@router.get("/{code}", response_model=CollegeRead, responses={404: NOT_FOUND_RESPONSE})
def get_college(code: str, db: Annotated[Session, Depends(get_db)]) -> CollegeRead:
    logger.info("Read college")
    return college_service.get_college(code, db)


@router.put("/{code}", response_model=CollegeRead, responses={404: NOT_FOUND_RESPONSE})
def update_college(
    code: str, college: CollegeUpdate, db: Annotated[Session, Depends(get_db)]
) -> CollegeRead:
    logger.info("Update college")
    return college_service.update_college(code, college, db)


@router.delete(
    "/{code}",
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
def delete_college(code: str, db: Annotated[Session, Depends(get_db)]) -> None:
    logger.info("Delete college")
    college_service.delete_college(code, db)
