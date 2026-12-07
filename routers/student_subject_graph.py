import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from db import get_db
from schemas.errors import NOT_FOUND_RESPONSE
from schemas.student_subject_graph import StudentShortestPath, StudentSubjectGraph
from schemas.students import StudentName
from services import student_subject_graph as graph_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/student-subject-graph", tags=["student-subject-graph"])


@router.get("", name="get_student_subject_graph")
def get(db: Annotated[Session, Depends(get_db)]) -> StudentSubjectGraph:
    logger.info("Read student-subject graph")
    return graph_service.get(db)


@router.get("/shortest-path", responses={404: NOT_FOUND_RESPONSE})
def shortest_path(
    source: Annotated[StudentName, Query(description="Starting student name")],
    target: Annotated[StudentName, Query(description="Destination student name")],
    db: Annotated[Session, Depends(get_db)],
) -> StudentShortestPath:
    logger.info("Find shortest path between students")
    return graph_service.shortest_path(source, target, db)
