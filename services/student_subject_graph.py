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


def build(db: Session) -> nx.Graph:
    graph = nx.Graph()

    for student in students.list_all(db):
        student_node_id = f"student:{student.id}"
        graph.add_node(student_node_id, name=student.name, kind="student")

        for subject in student.subjects:
            subject_node_id = f"subject:{subject}"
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


def shortest_path(source: str, target: str, db: Session) -> StudentShortestPath:
    graph = build(db)
    student_ids = {}
    for node_id, attributes in graph.nodes(data=True):
        if attributes["kind"] == "student":
            student_ids[attributes["name"]] = node_id

    if source not in student_ids or target not in student_ids:
        raise RecordNotFoundError

    try:
        node_ids = nx.shortest_path(graph, student_ids[source], student_ids[target])
    except nx.NetworkXNoPath:
        return StudentShortestPath(path=[], edge_count=None)

    path = []
    for node_id in node_ids:
        path.append(GraphNode(id=node_id, **graph.nodes[node_id]))
    return StudentShortestPath(path=path, edge_count=len(path) - 1)
