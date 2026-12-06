from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

COLLEGE_CODE_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9_-]*$"


class CollegeOption(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(min_length=1)
    code: str = Field(min_length=1)


class CollegeCreate(CollegeOption):
    model_config = ConfigDict(extra="forbid")
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    code: Annotated[str, StringConstraints(pattern=COLLEGE_CODE_PATTERN)]


class CollegeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class College(CollegeOption):
    id: int
