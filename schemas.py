from typing import List
from typing import Tuple

from pydantic import BaseModel
from pydantic import Field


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
    id: int
    title: str
    author: str
    publisher: str

    class Config:
        orm_mode = True
