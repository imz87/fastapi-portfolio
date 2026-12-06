import pytest
from sqlalchemy.orm import Session

from models import Colleges, Students
from schemas.students import StudentCreate, StudentRecord
from services import students as student_service
from services.exceptions import RecordNotFoundError, UnknownCollegeCodeError


@pytest.fixture
def student(db_session: Session, college: Colleges) -> Students:
    student = Students(name="Ada", subjects=["Math"], college_id=college.id)
    db_session.add(student)
    db_session.commit()
    return student


def test_add_student_resolves_college_code(db_session: Session, college: Colleges):
    record = student_service.add_student(
        StudentCreate(name="Ada", subjects=["Math"], college_code=college.code),
        db_session,
    )

    saved = db_session.get(Students, record.id)
    assert saved is not None
    assert saved.name == "Ada"
    assert saved.subjects == ["Math"]
    assert saved.college_id == college.id


def test_add_student_rejects_unknown_college_code(db_session: Session):
    with pytest.raises(UnknownCollegeCodeError):
        student_service.add_student(
            StudentCreate(name="Ada", college_code="UNKNOWN"), db_session
        )


def test_list_students_returns_empty_list_when_none_exist(db_session: Session):
    assert student_service.list_students(db_session) == []


def test_list_students_includes_college_codes(db_session: Session, student: Students):
    assert student_service.list_students(db_session) == [
        StudentRecord(id=student.id, name="Ada", subjects=["Math"], college_code="ENG")
    ]


def test_get_student_returns_record_with_college_code(
    db_session: Session, student: Students
):
    record = student_service.get_student(student.id, db_session)

    assert record == StudentRecord(
        id=student.id, name="Ada", subjects=["Math"], college_code="ENG"
    )


def test_get_student_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        student_service.get_student(1, db_session)


def test_update_student_persists_changes(db_session: Session, student: Students):
    next_college = Colleges(name="Science", code="SCI")
    db_session.add(next_college)
    db_session.commit()
    student_id = student.id

    record = student_service.update_student(
        student_id,
        StudentCreate(name="Sam", subjects=["Biology"], college_code="SCI"),
        db_session,
    )

    saved = db_session.get(Students, student_id)
    assert saved is not None
    assert saved.name == "Sam"
    assert saved.subjects == ["Biology"]
    assert saved.college_id == next_college.id
    assert record.college_code == "SCI"


def test_update_student_rejects_unknown_id(db_session: Session, college: Colleges):
    with pytest.raises(RecordNotFoundError):
        student_service.update_student(
            1, StudentCreate(name="Ada", college_code=college.code), db_session
        )


def test_update_student_rejects_unknown_college_without_changing_student(
    db_session: Session, student: Students
):
    with pytest.raises(UnknownCollegeCodeError):
        student_service.update_student(
            student.id, StudentCreate(name="Sam", college_code="UNKNOWN"), db_session
        )

    assert student.name == "Ada"
    assert student.subjects == ["Math"]


def test_delete_student_removes_only_student(db_session: Session, student: Students):
    student_id = student.id
    college_id = student.college_id

    student_service.delete_student(student_id, db_session)

    assert db_session.get(Students, student_id) is None
    assert db_session.get(Colleges, college_id) is not None


def test_delete_student_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        student_service.delete_student(1, db_session)
