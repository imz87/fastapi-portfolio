import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response, status
from sqlalchemy.orm import Session

from db import get_db
from schemas.errors import NOT_FOUND_RESPONSE, PROBLEM_DETAILS_CONTENT
from schemas.students import Student, StudentCreate, StudentUpdate
from services import students as student_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/students", tags=["students"])

StudentId = Annotated[int, Path(gt=0)]

STUDENT_WRITE_RESPONSES = {
    409: {
        "description": "The selected college is no longer available",
        "content": PROBLEM_DETAILS_CONTENT,
    },
    422: {
        "description": "Invalid request or unknown college",
        "content": {
            "application/json": {
                "schema": {"$ref": "#/components/schemas/HTTPValidationError"}
            },
            **PROBLEM_DETAILS_CONTENT,
        },
    },
}


@router.get("", name="list_students", response_model=list[Student])
def list_all(db: Annotated[Session, Depends(get_db)]) -> list[Student]:
    logger.info("List students")
    return student_service.list_all(db)


@router.post(
    "",
    name="create_student",
    response_model=Student,
    status_code=status.HTTP_201_CREATED,
    responses=STUDENT_WRITE_RESPONSES,
)
def create(student: StudentCreate, db: Annotated[Session, Depends(get_db)]) -> Student:
    logger.info("Create student")
    return student_service.add(student, db)


@router.get(
    "/{id}",
    name="get_student",
    response_model=Student,
    responses={404: NOT_FOUND_RESPONSE},
)
def get(id: StudentId, db: Annotated[Session, Depends(get_db)]) -> Student:
    logger.info("Read student")
    return student_service.get(id, db)


@router.put(
    "/{id}",
    name="update_student",
    response_model=Student,
    responses={404: NOT_FOUND_RESPONSE, **STUDENT_WRITE_RESPONSES},
)
def update(
    id: StudentId,
    student: StudentUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> Student:
    logger.info("Update student")
    return student_service.update(id, student, db)


@router.delete(
    "/{id}",
    name="delete_student",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses={404: NOT_FOUND_RESPONSE},
)
def delete(id: StudentId, db: Annotated[Session, Depends(get_db)]) -> None:
    logger.info("Delete student")
    student_service.delete(id, db)
