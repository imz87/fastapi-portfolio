import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import DUPLICATE_RECORD_RESPONSE, Student, StudentRecord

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
            "description": "Student ID already exists or college does not exist",
        }
    },
)
def add_student_to_db(student: StudentRecord, db: Annotated[Session, Depends(get_db)]):
    logger.info("Received POST /students/add_new")
    return services.add_student(student, db)
