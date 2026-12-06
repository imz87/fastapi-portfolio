from typing import List, Dict

from fastapi import FastAPI
from fastapi import Path, Query
from fastapi.middleware.cors import CORSMiddleware

from routers.apimodel import Student, Customer, Book, data

app = FastAPI()

origins = [
    "http://192.168.211.:8000",
    "http://localhost",
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def read_root():

    return {"message": print_city()}


def print_city() -> str:
    cities: List[str] = ["Mumbai", "Delhi", "Chennai"]
    city_names = ""
    for city in cities:
        city_names += city.upper() + ","

    return "Hello, FastAPI! How do you do? " + city_names


@app.get("/hello/{name}/{age}")
async def hello(
    *,
    name: str = Path(..., min_length=3, max_length=10),
    age: int = Path(..., ge=1, le=100),
    percent: float = Query(..., ge=0, le=100),
):
    return {"name": name, "age": age, percent: percent}


@app.get("/hello1/{name}/{age}")
async def hello1(name: str, age: int) -> Dict[str, object]:
    return {"name": name, "age": age}


@app.get("/hello-body")
async def hello_body(name: str, age: int) -> Dict[str, object]:
    return {"name": name, "age": age}


@app.get("/hello-man/{name}")
async def hello_man(name: str = Path(..., min_length=3, max_length=10)):
    return {"name": name}


@app.post("/students/")
async def student_data(s1: Student):
    return s1


@app.post("/students2/{college}")
async def student_data2(college: str, age: int, student: Student):
    retval = {"college": college, "age": age, **student.model_dump()}
    return retval


@app.post("/invoice")
async def getInvoice(c1: Customer):
    return c1



@app.post("/book")
def add_book(book: Book):
   data.append(book.model_dump())
   return data
