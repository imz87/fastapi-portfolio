from typing import List

from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def read_root():

    return {"message": print_city()}


def print_city() -> str:
    cities: List[str] = ["Mumbai", "Delhi", "Chennai"]
    city_names = ""
    for city in cities:
        city_names += city.upper() + ","

    return "Hello, FastAPI! How do you do? " + city_names


@app.get("/hello/{name}")
async def hello(name):
    return {"name": name}
