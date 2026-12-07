import pytest
from sqlalchemy.orm import Session

from models import Colleges, Students
from schemas.student_subject_graph import StudentSubjectGraph
from services import student_subject_graph as graph_service
from services.exceptions import RecordNotFoundError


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


@pytest.fixture
def path_students(db_session: Session, college: Colleges) -> dict[str, int]:
    students = [
        Students(name="Ada", subjects=["Math", "Programming"], college_id=college.id),
        Students(name="Grace", subjects=["Programming"], college_id=college.id),
        Students(name="Ben", subjects=["Math"], college_id=college.id),
        Students(name="Frida", subjects=[], college_id=college.id),
    ]
    db_session.add_all(students)
    db_session.commit()
    return {student.name: student.id for student in students}


def test_shortest_path_follows_shared_subjects(
    db_session: Session, path_students: dict[str, int]
):
    result = graph_service.shortest_path(
        path_students["Grace"], path_students["Ben"], db_session
    )

    assert [node.name for node in result.path] == [
        "Grace",
        "Programming",
        "Ada",
        "Math",
        "Ben",
    ]
    assert result.edge_count == 4


def test_shortest_path_returns_empty_path_for_disconnected_students(
    db_session: Session, path_students: dict[str, int]
):
    result = graph_service.shortest_path(
        path_students["Ada"], path_students["Frida"], db_session
    )

    assert result.path == []
    assert result.edge_count is None


def test_shortest_path_rejects_unknown_student_id(
    db_session: Session, path_students: dict[str, int]
):
    unknown_id = max(path_students.values()) + 1
    with pytest.raises(RecordNotFoundError):
        graph_service.shortest_path(path_students["Ada"], unknown_id, db_session)


def test_shortest_path_to_same_student_has_zero_edges(
    db_session: Session, path_students: dict[str, int]
):
    student_id = path_students["Ada"]
    result = graph_service.shortest_path(student_id, student_id, db_session)

    assert [node.name for node in result.path] == ["Ada"]
    assert result.edge_count == 0
