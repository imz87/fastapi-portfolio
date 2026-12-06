from sqlalchemy.orm import Session

from db import insert
from models import Books, Colleges, Students
from schemas import Book, College, StudentRecord


def add_book(b1: Book, db: Session) -> Book:
    book = Books(id=b1.id, title=b1.title, author=b1.author, publisher=b1.publisher)
    insert(db, book)
    return Book.model_validate(book)


def add_student(student: StudentRecord, db: Session) -> StudentRecord:
    record = Students(
        id=student.id,
        name=student.name,
        subjects=student.subjects,
        college_id=student.college_id,
    )
    insert(db, record)
    return StudentRecord.model_validate(record)


def add_college(college: College, db: Session) -> College:
    record = Colleges(id=college.id, name=college.name)
    insert(db, record)
    return College.model_validate(record)
