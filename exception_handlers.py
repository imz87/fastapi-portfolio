import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from db import DuplicateError, ForeignKeyError
from schemas import PROBLEM_JSON_MEDIA_TYPE, ProblemDetails
from services import UnknownCollegeCodeError

logger = logging.getLogger(__name__)


def _problem_response(problem: ProblemDetails) -> JSONResponse:
    return JSONResponse(
        status_code=problem.status,
        content=problem.model_dump(),
        media_type=PROBLEM_JSON_MEDIA_TYPE,
    )


async def handle_duplicate_error(
    request: Request, _exc: DuplicateError
) -> JSONResponse:
    logger.info("Rejected %s request: duplicate record", request.method)
    return _problem_response(
        ProblemDetails(
            type="/problems/duplicate-record",
            title="Duplicate record",
            status=status.HTTP_409_CONFLICT,
            detail="A record with the same unique value already exists.",
        )
    )


async def handle_foreign_key_error(
    request: Request, _exc: ForeignKeyError
) -> JSONResponse:
    logger.info("Rejected %s request: foreign-key conflict", request.method)
    return _problem_response(
        ProblemDetails(
            type="/problems/foreign-key-conflict",
            title="Foreign-key conflict",
            status=status.HTTP_409_CONFLICT,
            detail="A referenced record is missing or still in use.",
        )
    )


async def handle_unknown_college_code(
    request: Request, _exc: UnknownCollegeCodeError
) -> JSONResponse:
    logger.info("Rejected %s request: unknown college code", request.method)
    return _problem_response(
        ProblemDetails(
            type="/problems/unknown-college-code",
            title="Unknown college code",
            status=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="No college matches college_code. Use GET /colleges to find a valid code.",
        )
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DuplicateError, handle_duplicate_error)
    app.add_exception_handler(ForeignKeyError, handle_foreign_key_error)
    app.add_exception_handler(UnknownCollegeCodeError, handle_unknown_college_code)
