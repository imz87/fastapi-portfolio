from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from db import delete, insert, update
from models import Colleges, Students
from schemas.students import StudentCreate, StudentRecord
from services.exceptions import RecordNotFoundError, UnknownCollegeCodeError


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
