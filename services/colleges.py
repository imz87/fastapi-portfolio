from sqlalchemy import select
from sqlalchemy.orm import Session

from db import delete, insert, update
from models import Colleges
from schemas.colleges import College, CollegeCreate, CollegeOption, CollegeUpdate
from services.exceptions import RecordNotFoundError


def _get_college(code: str, db: Session) -> Colleges:
    college = db.scalar(select(Colleges).where(Colleges.code == code))
    if college is None:
        raise RecordNotFoundError
    return college


def add_college(college: CollegeCreate, db: Session) -> College:
    record = Colleges(name=college.name, code=college.code)
    insert(db, record)
    return College.model_validate(record)


def list_colleges(db: Session) -> list[CollegeOption]:
    records = db.scalars(select(Colleges).order_by(Colleges.name, Colleges.code))
    return [CollegeOption.model_validate(record) for record in records]


def get_college(code: str, db: Session) -> College:
    return College.model_validate(_get_college(code, db))


def update_college(code: str, college: CollegeUpdate, db: Session) -> College:
    record = _get_college(code, db)
    record.name = college.name
    update(db, record)
    return College.model_validate(record)


def delete_college(code: str, db: Session) -> None:
    delete(db, _get_college(code, db))
