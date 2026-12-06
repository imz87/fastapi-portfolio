from sqlalchemy import select
from sqlalchemy.orm import Session

import db as persistence
from models import Colleges, Students
from schemas.students import Student, StudentCreate
from services.exceptions import RecordNotFoundError, UnknownCollegeIdError


def _require_college(id: int, db: Session) -> None:
    if db.scalar(select(Colleges.id).where(Colleges.id == id)) is None:
        raise UnknownCollegeIdError


def _get_record(id: int, db: Session) -> Students:
    student = db.get(Students, id)
    if student is None:
        raise RecordNotFoundError
    return student


def add(student: StudentCreate, db: Session) -> Student:
    _require_college(student.college_id, db)

    record = Students(
        name=student.name,
        subjects=student.subjects,
        college_id=student.college_id,
    )
    persistence.insert(db, record)
    return Student.model_validate(record)


def list_all(db: Session) -> list[Student]:
    records = db.scalars(select(Students).order_by(Students.id))
    return [Student.model_validate(record) for record in records]


def get(id: int, db: Session) -> Student:
    return Student.model_validate(_get_record(id, db))


def update(id: int, student: StudentCreate, db: Session) -> Student:
    record = _get_record(id, db)
    _require_college(student.college_id, db)
    record.name = student.name
    record.subjects = student.subjects
    record.college_id = student.college_id
    persistence.update(db, record)
    return Student.model_validate(record)


def delete(id: int, db: Session) -> None:
    persistence.delete(db, _get_record(id, db))
