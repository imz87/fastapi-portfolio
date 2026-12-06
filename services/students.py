from sqlalchemy import Select, select
from sqlalchemy.orm import Session

import db as persistence
from models import Colleges, Students
from schemas.students import Student, StudentCreate, StudentUpdate
from services.exceptions import (
    RecordNotFoundError,
    UnknownCollegeCodeError,
    UnknownCollegeIdError,
)


def _resolve_college_id(code: str, db: Session) -> int:
    college_id = db.scalar(select(Colleges.id).where(Colleges.code == code))
    if college_id is None:
        raise UnknownCollegeCodeError
    return college_id


def _student_record(student: Students, college_code: str) -> Student:
    return Student(
        id=student.id,
        name=student.name,
        subjects=student.subjects,
        college_code=college_code,
    )


def _students_with_college_code() -> Select[tuple[Students, str]]:
    return select(Students, Colleges.code).join(Colleges)


def _get_for_write(id: int, db: Session) -> Students:
    student = db.get(Students, id)
    if student is None:
        raise RecordNotFoundError
    return student


def add(student: StudentCreate, db: Session) -> Student:
    college_code = db.scalar(
        select(Colleges.code).where(Colleges.id == student.college_id)
    )
    if college_code is None:
        raise UnknownCollegeIdError

    record = Students(
        name=student.name,
        subjects=student.subjects,
        college_id=student.college_id,
    )
    persistence.insert(db, record)
    return _student_record(record, college_code)


def list_all(db: Session) -> list[Student]:
    rows = db.execute(_students_with_college_code().order_by(Students.id))
    return [_student_record(student, code) for student, code in rows]


def get(id: int, db: Session) -> Student:
    row = db.execute(
        _students_with_college_code().where(Students.id == id)
    ).one_or_none()
    if row is None:
        raise RecordNotFoundError
    student, college_code = row
    return _student_record(student, college_code)


def update(id: int, student: StudentUpdate, db: Session) -> Student:
    record = _get_for_write(id, db)
    college_id = _resolve_college_id(student.college_code, db)
    record.name = student.name
    record.subjects = student.subjects
    record.college_id = college_id
    persistence.update(db, record)
    return _student_record(record, student.college_code)


def delete(id: int, db: Session) -> None:
    persistence.delete(db, _get_for_write(id, db))
