import pytest
from sqlalchemy.orm import Session

from db import DuplicateError, ForeignKeyError
from models import Colleges, Students
from schemas.colleges import CollegeCreate, CollegeRead, CollegeUpdate
from services import colleges as college_service
from services.exceptions import RecordNotFoundError


def test_add_college_persists_unique_code(db_session: Session):
    record = college_service.add_college(
        CollegeCreate(name="Engineering", code="ENG"), db_session
    )

    saved = db_session.get(Colleges, record.id)
    assert saved is not None
    assert saved.name == "Engineering"
    assert saved.code == "ENG"


def test_add_college_rejects_duplicate_code(db_session: Session, college: Colleges):
    with pytest.raises(DuplicateError):
        college_service.add_college(
            CollegeCreate(name="Other", code=college.code), db_session
        )


def test_list_colleges_returns_full_records_in_name_order(
    db_session: Session, college: Colleges
):
    arts = Colleges(name="Arts", code="ART")
    db_session.add(arts)
    db_session.commit()

    assert college_service.list_colleges(db_session) == [
        CollegeRead(id=arts.id, name="Arts", code="ART"),
        CollegeRead(id=college.id, name=college.name, code=college.code),
    ]


def test_get_college_finds_by_code(db_session: Session, college: Colleges):
    assert college_service.get_college("ENG", db_session) == CollegeRead(
        id=college.id, name="Engineering", code="ENG"
    )


def test_get_college_rejects_unknown_code(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        college_service.get_college("UNKNOWN", db_session)


def test_update_college_changes_name_without_changing_code(
    db_session: Session, college: Colleges
):
    college_id = college.id

    record = college_service.update_college(
        "ENG", CollegeUpdate(name="New name"), db_session
    )

    assert record == CollegeRead(id=college_id, name="New name", code="ENG")
    assert college_service.get_college("ENG", db_session) == record


def test_update_college_rejects_unknown_code(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        college_service.update_college(
            "UNKNOWN", CollegeUpdate(name="New name"), db_session
        )


def test_delete_college_removes_unused_college(db_session: Session, college: Colleges):
    college_id = college.id

    college_service.delete_college("ENG", db_session)

    assert db_session.get(Colleges, college_id) is None


def test_delete_college_rejects_unknown_code(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        college_service.delete_college("UNKNOWN", db_session)


def test_delete_college_with_students_preserves_both_records(
    db_session: Session, college: Colleges
):
    college_id = college.id
    student = Students(name="Ada", subjects=[], college_id=college_id)
    db_session.add(student)
    db_session.commit()
    student_id = student.id

    with pytest.raises(ForeignKeyError):
        college_service.delete_college("ENG", db_session)

    assert db_session.get(Colleges, college_id) is not None
    saved = db_session.get(Students, student_id)
    assert saved is not None
    assert saved.college_id == college_id
