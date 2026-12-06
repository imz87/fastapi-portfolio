import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import books, greetings, invoices, students

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)][%(name)] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S %z",
)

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

app.include_router(greetings.router)
app.include_router(students.router)
app.include_router(invoices.router)
app.include_router(books.router)
