from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from schemas.colleges import COLLEGE_CODE_PATTERN

StudentName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10)
]
SubjectName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: StudentName
    subjects: list[SubjectName] = Field(default_factory=list)
    college_id: int = Field(gt=0)


class StudentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: StudentName
    subjects: list[SubjectName] = Field(default_factory=list)
    college_code: Annotated[str, StringConstraints(pattern=COLLEGE_CODE_PATTERN)]


class Student(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(max_length=10)
    subjects: list[str] = Field(default_factory=list)
    college_code: str = Field(min_length=1)
    id: int
