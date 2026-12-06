import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response, status
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import (
    NOT_FOUND_RESPONSE,
    PROBLEM_DETAILS_CONTENT,
    StudentCreate,
    StudentRecord,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/students", tags=["students"])

StudentId = Annotated[int, Path(gt=0)]

STUDENT_WRITE_RESPONSES = {
    409: {
        "description": "The selected college is no longer available",
        "content": PROBLEM_DETAILS_CONTENT,
    },
    422: {
        "description": "Invalid request or unknown college code",
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/HTTPValidationError"}
            },
            **PROBLEM_DETAILS_CONTENT,
        },
    },
}


@router.get("", response_model=list[StudentRecord])
def list_students(db: Annotated[Session, Depends(get_db)]) -> list[StudentRecord]:
    logger.info("List students")
    return services.list_students(db)


@router.post(
    "",
    response_model=StudentRecord,
    status_code=status.HTTP_201_CREATED,
    responses=STUDENT_WRITE_RESPONSES,
)
def create_student(
    student: StudentCreate, db: Annotated[Session, Depends(get_db)]
) -> StudentRecord:
    logger.info("Create student")
    return services.add_student(student, db)


@router.get("/{id}", response_model=StudentRecord, responses={404: NOT_FOUND_RESPONSE})
def get_student(
    id: StudentId, db: Annotated[Session, Depends(get_db)]
) -> StudentRecord:
    logger.info("Read student")
    return services.get_student(id, db)


@router.put(
    "/{id}",
    response_model=StudentRecord,
    responses={404: NOT_FOUND_RESPONSE, **STUDENT_WRITE_RESPONSES},
)
def update_student(
    id: StudentId,
    student: StudentCreate,
    db: Annotated[Session, Depends(get_db)],
) -> StudentRecord:
    logger.info("Update student")
    return services.update_student(id, student, db)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses={404: NOT_FOUND_RESPONSE},
)
def delete_student(id: StudentId, db: Annotated[Session, Depends(get_db)]) -> None:
    logger.info("Delete student")
    services.delete_student(id, db)
