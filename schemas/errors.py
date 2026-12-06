from pydantic import BaseModel

PROBLEM_JSON_MEDIA_TYPE = "application/problem+json"


class ProblemDetails(BaseModel):
    type: str
    title: str
    status: int
    detail: str


PROBLEM_DETAILS_CONTENT = {
    PROBLEM_JSON_MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()}
}

NOT_FOUND_RESPONSE = {
    "description": "The requested record does not exist",
    "content": PROBLEM_DETAILS_CONTENT,
}
