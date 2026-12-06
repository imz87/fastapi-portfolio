import logging

from fastapi import APIRouter, Path, Query

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/")
async def read_root():
    logger.info("Received GET /")
    return {"message": print_city()}


def print_city() -> str:
    cities: list[str] = ["Mumbai", "Delhi", "Chennai"]
    city_names = ""
    for city in cities:
        city_names += city.upper() + ","

    return "Hello, FastAPI! How do you do? " + city_names


@router.get("/hello/{name}/{age}")
async def hello(
    *,
    name: str = Path(..., min_length=3, max_length=10),
    age: int = Path(..., ge=1, le=100),
    percent: float = Query(..., ge=0, le=100),
):
    logger.info("Received GET /hello/{name}/{age}")
    return {"name": name, "age": age, percent: percent}


@router.get("/hello1/{name}/{age}")
async def hello1(name: str, age: int) -> dict[str, object]:
    logger.info("Received GET /hello1/{name}/{age}")
    return {"name": name, "age": age}


@router.get("/hello-body")
async def hello_body(name: str, age: int) -> dict[str, object]:
    logger.info("Received GET /hello-body")
    return {"name": name, "age": age}


@router.get("/hello-man/{name}")
async def hello_man(name: str = Path(..., min_length=3, max_length=10)):
    logger.info("Received GET /hello-man/{name}")
    return {"name": name}
