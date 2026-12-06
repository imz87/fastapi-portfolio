import pytest
from pydantic import ValidationError

from schemas.colleges import CollegeCreate, CollegeUpdate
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


def test_student_input_rejects_college_code_as_a_reference():
    with pytest.raises(ValidationError) as error:
        StudentCreate.model_validate({"name": "Ada", "college_code": "ENG"})

    assert {issue["loc"] for issue in error.value.errors()} == {
        ("college_id",),
        ("college_code",),
    }


@pytest.mark.parametrize("code", ["", "ENG/1", "ENG 1", "_ENG"])
def test_college_rejects_malformed_codes(code: str):
    with pytest.raises(ValidationError) as error:
        CollegeCreate(name="Engineering", code=code)

    assert error.value.errors()[0]["loc"] == ("code",)


def test_college_name_is_trimmed_on_create_and_update():
    college = CollegeCreate(name=" Engineering  ", code="ENG")
    changes = CollegeUpdate(name=" Science  ")

    assert college.name == "Engineering"
    assert changes.name == "Science"


def test_college_name_cannot_be_blank_on_create_or_update():
    with pytest.raises(ValidationError) as create_error:
        CollegeCreate(name="    ", code="ENG")
    with pytest.raises(ValidationError) as update_error:
        CollegeUpdate(name="    ")

    assert create_error.value.errors()[0]["loc"] == ("name",)
    assert update_error.value.errors()[0]["loc"] == ("name",)
