import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import db
import models
from infra.logging_config import configure_logging
from routers import colleges, student_subject_graph, students
from services.exceptions import (
    RecordNotFoundError,
    UnknownCollegeIdError,
    handle_duplicate_error,
    handle_foreign_key_error,
    handle_record_not_found,
    handle_unexpected_error,
    handle_unknown_college_id,
)

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    models.Base.metadata.create_all(bind=db.engine)
    logger.info("Server started")
    try:
        yield
    finally:
        logger.info("server Shutdown")


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(db.DuplicateError, handle_duplicate_error)
    app.add_exception_handler(db.ForeignKeyError, handle_foreign_key_error)
    app.add_exception_handler(UnknownCollegeIdError, handle_unknown_college_id)
    app.add_exception_handler(RecordNotFoundError, handle_record_not_found)
    app.add_exception_handler(Exception, handle_unexpected_error)


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app)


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

app.include_router(students.router)
app.include_router(colleges.router)
app.include_router(student_subject_graph.router)
