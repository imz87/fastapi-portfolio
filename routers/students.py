import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import (
    DUPLICATE_RECORD_RESPONSE,
    PROBLEM_JSON_MEDIA_TYPE,
    ProblemDetails,
    Student,
    StudentCreate,
    StudentRecord,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/students/")
async def student_data(s1: Student):
    logger.info("Received POST /students/")
    return s1


@router.post("/students2/{college}")
async def student_data2(college: str, age: int, student: Student):
    logger.info("Received POST /students2/{college}")
    retval = {"college": college, "age": age, **student.model_dump()}
    return retval


@router.post(
    "/students/add_new",
    response_model=StudentRecord,
    responses={
        409: {
            **DUPLICATE_RECORD_RESPONSE,
            "description": "The selected college is no longer available",
        },
        422: {
            "description": "Invalid request or unknown college code",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/HTTPValidationError"}
                },
                PROBLEM_JSON_MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()},
            },
        },
    },
)
def add_student_to_db(student: StudentCreate, db: Annotated[Session, Depends(get_db)]):
    logger.info("Received POST /students/add_new")
    return services.add_student(student, db)
