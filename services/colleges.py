from sqlalchemy import select
from sqlalchemy.orm import Session

import db as persistence
from models import Colleges
from schemas.colleges import College, CollegeCreate, CollegeUpdate
from services.exceptions import RecordNotFoundError


def _get_record(id: int, db: Session) -> Colleges:
    college = db.get(Colleges, id)
    if college is None:
        raise RecordNotFoundError
    return college


def add(college: CollegeCreate, db: Session) -> College:
    record = Colleges(name=college.name, code=college.code)
    persistence.insert(db, record)
    return College.model_validate(record)


def list_all(db: Session) -> list[College]:
    records = db.scalars(select(Colleges).order_by(Colleges.name, Colleges.code))
    return [College.model_validate(record) for record in records]


def get(id: int, db: Session) -> College:
    return College.model_validate(_get_record(id, db))


def update(id: int, college: CollegeUpdate, db: Session) -> College:
    record = _get_record(id, db)
    record.name = college.name
    persistence.update(db, record)
    return College.model_validate(record)


def delete(id: int, db: Session) -> None:
    persistence.delete(db, _get_record(id, db))
