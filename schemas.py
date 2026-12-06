from typing import List
from typing import Tuple

from pydantic import BaseModel, ConfigDict, Field

PROBLEM_JSON_MEDIA_TYPE = "application/problem+json"


class ProblemDetails(BaseModel):
    type: str
    title: str
    status: int
    detail: str


class Student(BaseModel):
    id: int
    name: str = Field(None, title="The description of the item", max_length=10)
    subjects: List[str] = []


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
