import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import (
    DUPLICATE_RECORD_RESPONSE,
    NOT_FOUND_RESPONSE,
    PROBLEM_DETAILS_CONTENT,
    College,
    CollegeCreate,
    CollegeOption,
    CollegeUpdate,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/colleges", tags=["colleges"])


@router.get("", response_model=list[CollegeOption])
def list_colleges(db: Annotated[Session, Depends(get_db)]) -> list[CollegeOption]:
    logger.info("List colleges")
    return services.list_colleges(db)


@router.post(
    "",
    response_model=College,
    status_code=status.HTTP_201_CREATED,
    responses={409: DUPLICATE_RECORD_RESPONSE},
)
def create_college(
    college: CollegeCreate, db: Annotated[Session, Depends(get_db)]
) -> College:
    logger.info("Create college")
    return services.add_college(college, db)


@router.get("/{code}", response_model=College, responses={404: NOT_FOUND_RESPONSE})
def get_college(code: str, db: Annotated[Session, Depends(get_db)]) -> College:
    logger.info("Read college")
    return services.get_college(code, db)


@router.put("/{code}", response_model=College, responses={404: NOT_FOUND_RESPONSE})
def update_college(
    code: str, college: CollegeUpdate, db: Annotated[Session, Depends(get_db)]
) -> College:
    logger.info("Update college")
    return services.update_college(code, college, db)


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
    services.delete_college(code, db)
