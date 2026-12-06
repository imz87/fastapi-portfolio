import pytest
from sqlalchemy.orm import Session

from db import ForeignKeyError
from models import Colleges, Students
from schemas.colleges import College, CollegeCreate
from services import colleges as college_service
from services.exceptions import RecordNotFoundError


def test_add_persists_name(db_session: Session):
    record = college_service.add(CollegeCreate(name="Engineering"), db_session)

    saved = db_session.get(Colleges, record.id)
    assert saved is not None
    assert saved.name == "Engineering"


def test_list_all_returns_full_records_in_name_order(
    db_session: Session, college: Colleges
):
    arts = Colleges(name="Arts")
    db_session.add(arts)
    db_session.commit()

    assert college_service.list_all(db_session) == [
        College(id=arts.id, name="Arts"),
        College(id=college.id, name=college.name),
    ]


def test_get_finds_by_id(db_session: Session, college: Colleges):
    assert college_service.get(college.id, db_session) == College(
        id=college.id, name="Engineering"
    )


def test_get_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        college_service.get(1, db_session)


def test_update_changes_name_without_changing_id(
    db_session: Session, college: Colleges
):
    college_id = college.id

    record = college_service.update(
        college_id, CollegeCreate(name="New name"), db_session
    )

    assert record == College(id=college_id, name="New name")
    assert college_service.get(college_id, db_session) == record


def test_update_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        college_service.update(1, CollegeCreate(name="New name"), db_session)


def test_delete_removes_unused_record(db_session: Session, college: Colleges):
    college_id = college.id

    college_service.delete(college_id, db_session)

    assert db_session.get(Colleges, college_id) is None


def test_delete_rejects_unknown_id(db_session: Session):
    with pytest.raises(RecordNotFoundError):
        college_service.delete(1, db_session)


def test_delete_with_students_preserves_both_records(
    db_session: Session, college: Colleges
):
    college_id = college.id
    student = Students(name="Ada", subjects=[], college_id=college_id)
    db_session.add(student)
    db_session.commit()
    student_id = student.id

    with pytest.raises(ForeignKeyError):
        college_service.delete(college_id, db_session)

    assert db_session.get(Colleges, college_id) is not None
    saved = db_session.get(Students, student_id)
    assert saved is not None
    assert saved.college_id == college_id
