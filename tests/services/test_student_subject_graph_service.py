from sqlalchemy.orm import Session

from models import Colleges, Students
from schemas.student_subject_graph import StudentSubjectGraph
from services import student_subject_graph as graph_service


def test_get_returns_empty_graph_when_no_students_exist(db_session: Session):
    assert graph_service.get(db_session) == StudentSubjectGraph(nodes=[], edges=[])


def test_get_links_students_to_one_shared_subject(
    db_session: Session, college: Colleges
):
    first = Students(name="Ada", subjects=["Math", "Math"], college_id=college.id)
    second = Students(name="Ben", subjects=["Math"], college_id=college.id)
    db_session.add_all([first, second])
    db_session.commit()

    graph = graph_service.get(db_session)

    first_id = f"student:{first.id}"
    second_id = f"student:{second.id}"
    assert {(node.id, node.name, node.kind) for node in graph.nodes} == {
        (first_id, "Ada", "student"),
        (second_id, "Ben", "student"),
        ("subject:Math", "Math", "subject"),
    }
    assert len(graph.edges) == 2
    assert {frozenset((edge.source, edge.target)) for edge in graph.edges} == {
        frozenset((first_id, "subject:Math")),
        frozenset((second_id, "subject:Math")),
    }


def test_build_keeps_student_without_subjects(db_session: Session, college: Colleges):
    student = Students(name="Ada", subjects=[], college_id=college.id)
    db_session.add(student)
    db_session.commit()

    graph = graph_service.build(db_session)

    assert list(graph.nodes) == [f"student:{student.id}"]
    assert graph.number_of_edges() == 0
