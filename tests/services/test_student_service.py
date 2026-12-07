import pytest
from sqlalchemy.orm import Session

from db import DuplicateError
from models import Colleges, Students
from schemas.students import Student, StudentCreate
from services import students as student_service
from services.exceptions import RecordNotFoundError, UnknownCollegeIdError


@pytest.fixture
def student(db_session: Session, college: Colleges) -> Students:
    student = Students(name="Ada", subjects=["Math"], college_id=college.id)
    db_session.add(student)
    db_session.commit()
    return student


def test_add_links_college_by_id(db_session: Session, college: Colleges):
    record = student_service.add(
        StudentCreate(name="Ada", subjects=["Math"], college_id=college.id),
        db_session,
    )

    saved = db_session.get(Students, record.id)
    assert saved is not None
    assert saved.name == "Ada"
    assert saved.subjects == ["Math"]
    assert saved.college_id == college.id
    assert record.college_id == college.id


def test_add_rejects_unknown_college_id(db_session: Session):
    with pytest.raises(UnknownCollegeIdError):
        student_service.add(StudentCreate(name="Ada", college_id=1), db_session)


def test_add_rejects_duplicate_name_across_colleges(
    db_session: Session, student: Students
):
    other_college = Colleges(name="Science")
    db_session.add(other_college)
    db_session.commit()

    with pytest.raises(DuplicateError):
        student_service.add(
            StudentCreate(name=student.name, college_id=other_college.id), db_session
        )


def test_list_all_returns_empty_list_when_none_exist(db_session: Session):
    assert student_service.list_all(db_session) == []


def test_list_all_includes_college_ids(db_session: Session, student: Students):
    assert student_service.list_all(db_session) == [
        Student(
            id=student.id, name="Ada", subjects=["Math"], college_id=student.college_id
        )
    ]


def test_get_returns_record_with_college_id(db_session: Session, student: Students):
    record = student_service.get(student.id, db_session)

    assert record == Student(
        id=student.id, name="Ada", subjects=["Math"], college_id=student.college_id
    )


def test_get_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        student_service.get(1, db_session)


def test_update_persists_changes(db_session: Session, student: Students):
    next_college = Colleges(name="Science")
    db_session.add(next_college)
    db_session.commit()
    student_id = student.id

    record = student_service.update(
        student_id,
        StudentCreate(name="Sam", subjects=["Biology"], college_id=next_college.id),
        db_session,
    )

    saved = db_session.get(Students, student_id)
    assert saved is not None
    assert saved.name == "Sam"
    assert saved.subjects == ["Biology"]
    assert saved.college_id == next_college.id
    assert record.college_id == next_college.id


def test_update_rejects_duplicate_name_without_changing_record(
    db_session: Session, student: Students
):
    other_student = Students(name="Ben", subjects=[], college_id=student.college_id)
    db_session.add(other_student)
    db_session.commit()

    with pytest.raises(DuplicateError):
        student_service.update(
            student.id,
            StudentCreate(name=other_student.name, college_id=student.college_id),
            db_session,
        )

    assert student.name == "Ada"


def test_update_rejects_unknown_id(db_session: Session, college: Colleges):
    with pytest.raises(RecordNotFoundError):
        student_service.update(
            1, StudentCreate(name="Ada", college_id=college.id), db_session
        )


def test_update_rejects_unknown_college_without_changing_record(
    db_session: Session, student: Students
):
    college_id = student.college_id
    with pytest.raises(UnknownCollegeIdError):
        student_service.update(
            student.id, StudentCreate(name="Sam", college_id=college_id + 1), db_session
        )

    assert student.name == "Ada"
    assert student.subjects == ["Math"]
    assert student.college_id == college_id


def test_delete_preserves_college(db_session: Session, student: Students):
    student_id = student.id
    college_id = student.college_id

    student_service.delete(student_id, db_session)

    assert db_session.get(Students, student_id) is None
    assert db_session.get(Colleges, college_id) is not None


def test_delete_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        student_service.delete(1, db_session)
