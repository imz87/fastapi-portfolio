from sqlalchemy import JSON, Column, ForeignKey, Integer, String

from db import Base


class Books(Base):
    __tablename__ = "book"
    id = Column(Integer, primary_key=True, nullable=False)
    title = Column(String(50), unique=True)
    author = Column(String(50))
    publisher = Column(String(50))


class Students(Base):
    __tablename__ = "student"
    id = Column(Integer, primary_key=True)
    name = Column(String(10), nullable=False)
    subjects = Column(JSON, nullable=False)
    college_id = Column(Integer, ForeignKey("college.id"), nullable=False)


class Colleges(Base):
    __tablename__ = "college"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    code = Column(String, nullable=False, unique=True, index=True)
