import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import services
from db import get_db
from schemas import DUPLICATE_RECORD_RESPONSE, College, CollegeCreate, CollegeOption

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/colleges/add_new",
    response_model=College,
    responses={409: DUPLICATE_RECORD_RESPONSE},
)
def add_college_to_db(college: CollegeCreate, db: Annotated[Session, Depends(get_db)]):
    logger.info("Received POST /colleges/add_new")
    return services.add_college(college, db)


@router.get("/colleges", response_model=list[CollegeOption])
def list_colleges(db: Annotated[Session, Depends(get_db)]):
    logger.info("Received GET /colleges")
    return services.list_colleges(db)
