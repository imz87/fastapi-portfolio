import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response, status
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

CollegeId = Annotated[int, Path(gt=0)]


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
    "/{id}",
    name="get_college",
    response_model=College,
    responses={404: NOT_FOUND_RESPONSE},
)
def get(id: CollegeId, db: Annotated[Session, Depends(get_db)]) -> College:
    logger.info("Read college")
    return college_service.get(id, db)


@router.put(
    "/{id}",
    name="update_college",
    response_model=College,
    responses={404: NOT_FOUND_RESPONSE},
)
def update(
    id: CollegeId, college: CollegeUpdate, db: Annotated[Session, Depends(get_db)]
) -> College:
    logger.info("Update college")
    return college_service.update(id, college, db)


@router.delete(
    "/{id}",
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
def delete(id: CollegeId, db: Annotated[Session, Depends(get_db)]) -> None:
    logger.info("Delete college")
    college_service.delete(id, db)
