from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

StudentName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10)
]


class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: StudentName
    subjects: list[
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    ] = Field(default_factory=list)
    college_id: int = Field(gt=0)


class Student(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)
    name: str = Field(max_length=10)
    subjects: list[str] = Field(default_factory=list)
    college_id: int
    id: int
