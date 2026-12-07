from typing import Literal

from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    name: str
    kind: Literal["student", "subject"]


class GraphEdge(BaseModel):
    source: str
    target: str


class StudentSubjectGraph(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class StudentShortestPath(BaseModel):
    path: list[GraphNode]
    edge_count: int | None
