import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import db
import models
from routers import books, greetings, invoices, students
from schemas import PROBLEM_JSON_MEDIA_TYPE, ProblemDetails

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s][%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S %z",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    models.Base.metadata.create_all(bind=db.engine)
    yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(db.DuplicateError)
async def handle_duplicate_error(
    request: Request, _exc: db.DuplicateError
) -> JSONResponse:
    logger.info("Rejected %s request: duplicate record", request.method)
    problem = ProblemDetails(
        type="/problems/duplicate-record",
        title="Duplicate record",
        status=status.HTTP_409_CONFLICT,
        detail="A record with the same unique value already exists.",
    )
    return JSONResponse(
        status_code=problem.status,
        content=problem.model_dump(),
        media_type=PROBLEM_JSON_MEDIA_TYPE,
    )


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

app.include_router(greetings.router)
app.include_router(students.router)
app.include_router(invoices.router)
app.include_router(books.router)
