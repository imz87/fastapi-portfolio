import logging

from fastapi import APIRouter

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
