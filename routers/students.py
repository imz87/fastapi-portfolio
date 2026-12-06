from fastapi import APIRouter

from schemas import Student

router = APIRouter()


@router.post("/students/")
async def student_data(s1: Student):
    return s1


@router.post("/students2/{college}")
async def student_data2(college: str, age: int, student: Student):
    retval = {"college": college, "age": age, **student.model_dump()}
    return retval
