from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class CollegeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class College(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(min_length=1)
    id: int
