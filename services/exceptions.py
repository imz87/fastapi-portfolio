import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse

from db import DuplicateError, ForeignKeyError
from schemas.errors import PROBLEM_JSON_MEDIA_TYPE, ProblemDetails

logger = logging.getLogger(__name__)


class UnknownCollegeIdError(Exception):
    """No college matches the submitted ID."""


class RecordNotFoundError(Exception):
    """The requested record does not exist."""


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


async def handle_unknown_college_id(
    request: Request, _exc: UnknownCollegeIdError
) -> JSONResponse:
    logger.info("Rejected %s request: unknown college ID", request.method)
    return _problem_response(
        ProblemDetails(
            type="/problems/unknown-college-id",
            title="Unknown college ID",
            status=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="No college matches college_id. Use GET /colleges to find a valid ID.",
        )
    )


async def handle_record_not_found(
    request: Request, _exc: RecordNotFoundError
) -> JSONResponse:
    logger.info("Rejected %s request: record not found", request.method)
    return _problem_response(
        ProblemDetails(
            type="/problems/record-not-found",
            title="Record not found",
            status=status.HTTP_404_NOT_FOUND,
            detail="The requested record does not exist.",
        )
    )


async def handle_unexpected_error(_request: Request, _exc: Exception) -> JSONResponse:
    return _problem_response(
        ProblemDetails(
            type="/problems/internal-server-error",
            title="Internal Server Error",
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
        )
    )
