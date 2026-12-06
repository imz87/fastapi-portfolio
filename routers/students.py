import logging

from fastapi import APIRouter

from schemas import Student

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
