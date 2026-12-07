from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from schemas.student_subject_graph import GraphEdge, GraphNode, StudentSubjectGraph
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
