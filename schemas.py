from typing import List
from typing import Tuple

from pydantic import BaseModel, ConfigDict, Field

PROBLEM_JSON_MEDIA_TYPE = "application/problem+json"


class ProblemDetails(BaseModel):
    type: str
    title: str
    status: int
    detail: str


DUPLICATE_RECORD_RESPONSE = {
    "description": "A record with the same unique value already exists",
    "content": {
        PROBLEM_JSON_MEDIA_TYPE: {"schema": ProblemDetails.model_json_schema()}
    },
}


class Student(BaseModel):
    id: int
    name: str = Field(None, title="The description of the item", max_length=10)
    subjects: List[str] = []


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


class College(CollegeOption):
    id: int


class Supplier(BaseModel):
    supplierID: int
    supplierName: str


class Product(BaseModel):
    productID: int
    prodname: str
    price: int
    supp: Supplier


class Customer(BaseModel):
    custID: int
    custname: str
    prod: Tuple[Product]


class Book(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    publisher: str
