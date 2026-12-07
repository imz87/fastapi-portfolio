from sqlalchemy import JSON, Column, ForeignKey, Index, Integer, String

from db import Base


class Students(Base):
    __tablename__ = "student"
    __table_args__ = (Index("ix_student_name", "name", unique=True),)

    id = Column(Integer, primary_key=True)
    name = Column(String(10), nullable=False)
    subjects = Column(JSON, nullable=False)
    college_id = Column(Integer, ForeignKey("college.id"), nullable=False)


class Colleges(Base):
    __tablename__ = "college"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
