import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from schemas.student_subject_graph import StudentSubjectGraph
from services import student_subject_graph as graph_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/student-subject-graph", tags=["student-subject-graph"])


@router.get("", name="get_student_subject_graph")
def get(db: Annotated[Session, Depends(get_db)]) -> StudentSubjectGraph:
    logger.info("Read student-subject graph")
    return graph_service.get(db)
