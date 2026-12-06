from pydantic import BaseModel, ConfigDict, Field

PROBLEM_JSON_MEDIA_TYPE = "application/problem+json"


class ProblemDetails(BaseModel):
    type: str
    title: str
    status: int
    detail: str


PROBLEM_DETAILS_CONTENT = {
    PROBLEM_JSON_MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()}
}

DUPLICATE_RECORD_RESPONSE = {
    "description": "A record with the same unique value already exists",
    "content": PROBLEM_DETAILS_CONTENT,
}
NOT_FOUND_RESPONSE = {
    "description": "The requested record does not exist",
    "content": PROBLEM_DETAILS_CONTENT,
}


class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(max_length=10)
    subjects: list[str] = Field(default_factory=list)
    college_code: str = Field(min_length=1)


class StudentRecord(StudentCreate):
    id: int


class CollegeOption(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(min_length=1)
    code: str = Field(min_length=1)


class CollegeCreate(CollegeOption):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


class CollegeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)


class College(CollegeOption):
    id: int
