import networkx as nx
from sqlalchemy.orm import Session

from schemas.student_subject_graph import (
    GraphEdge,
    GraphNode,
    StudentShortestPath,
    StudentSubjectGraph,
)
from services import students
from services.exceptions import RecordNotFoundError


def _student_node_id(student_id: int) -> str:
    return f"student:{student_id}"


def _subject_node_id(subject: str) -> str:
    return f"subject:{subject}"


def build(db: Session) -> nx.Graph:
    graph = nx.Graph()

    for student in students.list_all(db):
        student_node_id = _student_node_id(student.id)
        graph.add_node(student_node_id, name=student.name, kind="student")

        for subject in student.subjects:
            subject_node_id = _subject_node_id(subject)
            graph.add_node(subject_node_id, name=subject, kind="subject")
            graph.add_edge(student_node_id, subject_node_id)

    return graph


def get(db: Session) -> StudentSubjectGraph:
    graph = build(db)
    nodes = []
    for node_id, attributes in graph.nodes(data=True):
        nodes.append(GraphNode(id=node_id, **attributes))

    edges = []
    for source, target in graph.edges:
        edges.append(GraphEdge(source=source, target=target))

    return StudentSubjectGraph(nodes=nodes, edges=edges)


def shortest_path(source: int, target: int, db: Session) -> StudentShortestPath:
    graph = build(db)
    source_node_id = _student_node_id(source)
    target_node_id = _student_node_id(target)

    if source_node_id not in graph or target_node_id not in graph:
        raise RecordNotFoundError

    try:
        node_ids = nx.shortest_path(graph, source_node_id, target_node_id)
    except nx.NetworkXNoPath:
        return StudentShortestPath(path=[], edge_count=None)

    path = []
    for node_id in node_ids:
        path.append(GraphNode(id=node_id, **graph.nodes[node_id]))
    return StudentShortestPath(path=path, edge_count=len(path) - 1)
