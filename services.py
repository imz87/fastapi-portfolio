from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from db import delete, insert, update
from models import Colleges, Students
from schemas import (
    College,
    CollegeCreate,
    CollegeOption,
    CollegeUpdate,
    StudentCreate,
    StudentRecord,
)


class UnknownCollegeCodeError(Exception):
    """No college matches the submitted code."""


class RecordNotFoundError(Exception):
    """The requested record does not exist."""


def _resolve_college_id(code: str, db: Session) -> int:
    college_id = db.scalar(select(Colleges.id).where(Colleges.code == code))
    if college_id is None:
        raise UnknownCollegeCodeError
    return college_id


def _student_record(student: Students, college_code: str) -> StudentRecord:
    return StudentRecord(
        id=student.id,
        name=student.name,
        subjects=student.subjects,
        college_code=college_code,
    )


def _students_with_college_code() -> Select[tuple[Students, str]]:
    return select(Students, Colleges.code).join(Colleges)


def _get_student_for_write(id: int, db: Session) -> Students:
    student = db.get(Students, id)
    if student is None:
        raise RecordNotFoundError
    return student


def _get_college(code: str, db: Session) -> Colleges:
    college = db.scalar(select(Colleges).where(Colleges.code == code))
    if college is None:
        raise RecordNotFoundError
    return college


def add_student(student: StudentCreate, db: Session) -> StudentRecord:
    college_id = _resolve_college_id(student.college_code, db)

    record = Students(
        name=student.name,
        subjects=student.subjects,
        college_id=college_id,
    )
    insert(db, record)
    return _student_record(record, student.college_code)


def list_students(db: Session) -> list[StudentRecord]:
    rows = db.execute(_students_with_college_code().order_by(Students.id))
    return [_student_record(student, code) for student, code in rows]


def get_student(id: int, db: Session) -> StudentRecord:
    row = db.execute(
        _students_with_college_code().where(Students.id == id)
    ).one_or_none()
    if row is None:
        raise RecordNotFoundError
    student, college_code = row
    return _student_record(student, college_code)


def update_student(id: int, student: StudentCreate, db: Session) -> StudentRecord:
    record = _get_student_for_write(id, db)
    college_id = _resolve_college_id(student.college_code, db)
    record.name = student.name
    record.subjects = student.subjects
    record.college_id = college_id
    update(db, record)
    return _student_record(record, student.college_code)


def delete_student(id: int, db: Session) -> None:
    delete(db, _get_student_for_write(id, db))


def add_college(college: CollegeCreate, db: Session) -> College:
    record = Colleges(name=college.name, code=college.code)
    insert(db, record)
    return College.model_validate(record)


def list_colleges(db: Session) -> list[CollegeOption]:
    records = db.scalars(select(Colleges).order_by(Colleges.name, Colleges.code))
    return [CollegeOption.model_validate(record) for record in records]


def get_college(code: str, db: Session) -> College:
    return College.model_validate(_get_college(code, db))


def update_college(code: str, college: CollegeUpdate, db: Session) -> College:
    record = _get_college(code, db)
    record.name = college.name
    update(db, record)
    return College.model_validate(record)


def delete_college(code: str, db: Session) -> None:
    delete(db, _get_college(code, db))
