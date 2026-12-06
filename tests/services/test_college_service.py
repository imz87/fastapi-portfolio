import pytest
from sqlalchemy.orm import Session

import services
from db import DuplicateError, ForeignKeyError
from models import Colleges, Students
from schemas import College, CollegeCreate, CollegeOption, CollegeUpdate
from services import RecordNotFoundError


def test_add_college_persists_unique_code(db_session: Session):
    record = services.add_college(
        CollegeCreate(name="Engineering", code="ENG"), db_session
    )

    saved = db_session.get(Colleges, record.id)
    assert saved is not None
    assert saved.name == "Engineering"
    assert saved.code == "ENG"


def test_add_college_rejects_duplicate_code(db_session: Session, college: Colleges):
    with pytest.raises(DuplicateError):
        services.add_college(CollegeCreate(name="Other", code=college.code), db_session)


def test_list_colleges_returns_names_and_codes_in_name_order(
    db_session: Session, college: Colleges
):
    db_session.add(Colleges(name="Arts", code="ART"))
    db_session.commit()

    assert services.list_colleges(db_session) == [
        CollegeOption(name="Arts", code="ART"),
        CollegeOption(name=college.name, code=college.code),
    ]


def test_get_college_finds_by_code(db_session: Session, college: Colleges):
    assert services.get_college("ENG", db_session) == College(
        id=college.id, name="Engineering", code="ENG"
    )


def test_get_college_rejects_unknown_code(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        services.get_college("UNKNOWN", db_session)


def test_update_college_changes_name_without_changing_code(
    db_session: Session, college: Colleges
):
    college_id = college.id

    record = services.update_college("ENG", CollegeUpdate(name="New name"), db_session)

    assert record == College(id=college_id, name="New name", code="ENG")
    assert services.get_college("ENG", db_session) == record


def test_update_college_rejects_unknown_code(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        services.update_college("UNKNOWN", CollegeUpdate(name="New name"), db_session)


def test_delete_college_removes_unused_college(db_session: Session, college: Colleges):
    college_id = college.id

    services.delete_college("ENG", db_session)

    assert db_session.get(Colleges, college_id) is None


def test_delete_college_rejects_unknown_code(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        services.delete_college("UNKNOWN", db_session)


def test_delete_college_with_students_preserves_both_records(
    db_session: Session, college: Colleges
):
    college_id = college.id
    student = Students(name="Ada", subjects=[], college_id=college_id)
    db_session.add(student)
    db_session.commit()
    student_id = student.id

    with pytest.raises(ForeignKeyError):
        services.delete_college("ENG", db_session)

    assert db_session.get(Colleges, college_id) is not None
    saved = db_session.get(Students, student_id)
    assert saved is not None
    assert saved.college_id == college_id
