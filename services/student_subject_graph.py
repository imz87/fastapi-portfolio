import networkx as nx
from sqlalchemy.orm import Session

from schemas.student_subject_graph import GraphEdge, GraphNode, StudentSubjectGraph
from services import students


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
