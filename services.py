from sqlalchemy import select
from sqlalchemy.orm import Session

from db import insert
from models import Books, Colleges, Students
from schemas import (
    Book,
    College,
    CollegeCreate,
    CollegeOption,
    StudentCreate,
    StudentRecord,
)


class UnknownCollegeCodeError(Exception):
    """No college matches the submitted code."""


def add_book(b1: Book, db: Session) -> Book:
    book = Books(id=b1.id, title=b1.title, author=b1.author, publisher=b1.publisher)
    insert(db, book)
    return Book.model_validate(book)


def add_student(student: StudentCreate, db: Session) -> StudentRecord:
    college_id = db.scalar(
        select(Colleges.id).where(Colleges.code == student.college_code)
    )
    if college_id is None:
        raise UnknownCollegeCodeError

    record = Students(
        name=student.name,
        subjects=student.subjects,
        college_id=college_id,
    )
    insert(db, record)
    return StudentRecord(
        id=record.id,
        name=record.name,
        subjects=record.subjects,
        college_code=student.college_code,
    )


def add_college(college: CollegeCreate, db: Session) -> College:
    record = Colleges(name=college.name, code=college.code)
    insert(db, record)
    return College.model_validate(record)


def list_colleges(db: Session) -> list[CollegeOption]:
    records = db.scalars(select(Colleges).order_by(Colleges.name, Colleges.code))
    return [CollegeOption.model_validate(record) for record in records]
