from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from schemas.student_subject_graph import (
    GraphEdge,
    GraphNode,
    StudentShortestPath,
    StudentSubjectGraph,
)
from services import student_subject_graph as graph_service


def test_get(client: TestClient, session: Session):
    graph = StudentSubjectGraph(
        nodes=[
            GraphNode(id="student:1", name="Ada", kind="student"),
            GraphNode(id="subject:Math", name="Math", kind="subject"),
        ],
        edges=[GraphEdge(source="student:1", target="subject:Math")],
    )

    with patch.object(graph_service, "get", autospec=True, return_value=graph) as get:
        response = client.get("/student-subject-graph")

    assert response.status_code == 200
    assert response.json() == graph.model_dump()
    get.assert_called_once_with(session)


def test_shortest_path(client: TestClient, session: Session):
    result = StudentShortestPath(
        path=[
            GraphNode(id="student:1", name="Ada", kind="student"),
            GraphNode(id="subject:Math", name="Math", kind="subject"),
            GraphNode(id="student:2", name="Ben", kind="student"),
        ],
        edge_count=2,
    )

    with patch.object(
        graph_service, "shortest_path", autospec=True, return_value=result
    ) as shortest_path:
        response = client.get(
            "/student-subject-graph/shortest-path",
            params={"source": " Ada ", "target": "Ben"},
        )

    assert response.status_code == 200
    assert response.json() == result.model_dump()
    shortest_path.assert_called_once_with("Ada", "Ben", session)
