import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import db
import models
from exception_handlers import register_exception_handlers
from routers import books, colleges, greetings, invoices, students

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s][%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S %z",
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    models.Base.metadata.create_all(bind=db.engine)
    yield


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

app.include_router(greetings.router)
app.include_router(students.router)
app.include_router(invoices.router)
app.include_router(books.router)
app.include_router(colleges.router)
