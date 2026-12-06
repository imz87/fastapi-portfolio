import pytest
from pydantic import ValidationError

from schemas.colleges import CollegeCreate
from schemas.students import StudentCreate


@pytest.mark.parametrize("name", ["", "   ", "ElevenChars"])
def test_student_name_must_have_one_to_ten_characters(name: str):
    with pytest.raises(ValidationError) as error:
        StudentCreate(name=name, college_id=1)

    assert error.value.errors()[0]["loc"] == ("name",)


def test_student_names_and_subjects_are_trimmed():
    student = StudentCreate(
        name="  Alexandria  ",
        subjects=["  Math  "],
        college_id=1,
    )

    assert student.name == "Alexandria"
    assert student.subjects == ["Math"]
    assert student.college_id == 1


def test_student_rejects_blank_subjects():
    with pytest.raises(ValidationError) as error:
        StudentCreate(name="Ada", subjects=["   "], college_id=1)

    assert error.value.errors()[0]["loc"] == ("subjects", 0)


@pytest.mark.parametrize("college_id", [0, -1])
def test_student_input_requires_positive_college_id(college_id: int):
    with pytest.raises(ValidationError) as error:
        StudentCreate(name="Ada", college_id=college_id)

    assert error.value.errors()[0]["loc"] == ("college_id",)


def test_college_name_is_trimmed():
    college = CollegeCreate(name=" Engineering  ")
    assert college.name == "Engineering"


def test_college_name_cannot_be_blank():
    with pytest.raises(ValidationError) as error:
        CollegeCreate(name="    ")

    assert error.value.errors()[0]["loc"] == ("name",)
