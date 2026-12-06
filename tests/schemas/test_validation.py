import pytest
from pydantic import ValidationError

from schemas.colleges import CollegeCreate, CollegeUpdate
from schemas.students import StudentCreate


@pytest.mark.parametrize("name", ["", "   ", "ElevenChars"])
def test_student_name_must_have_one_to_ten_characters(name: str):
    with pytest.raises(ValidationError) as error:
        StudentCreate(name=name, college_code="ENG")

    assert error.value.errors()[0]["loc"] == ("name",)


def test_student_names_and_subjects_are_trimmed():
    student = StudentCreate(
        name="  Alexandria  ",
        subjects=["  Math  "],
        college_code="Eng-01",
    )

    assert student.name == "Alexandria"
    assert student.subjects == ["Math"]
    assert student.college_code == "Eng-01"


def test_student_rejects_blank_subjects():
    with pytest.raises(ValidationError) as error:
        StudentCreate(name="Ada", subjects=["   "], college_code="ENG")

    assert error.value.errors()[0]["loc"] == ("subjects", 0)


@pytest.mark.parametrize("code", ["", "ENG/1", "ENG 1", "_ENG"])
def test_student_and_college_inputs_use_the_same_code_format(code: str):
    with pytest.raises(ValidationError) as student_error:
        StudentCreate(name="Ada", college_code=code)
    with pytest.raises(ValidationError) as college_error:
        CollegeCreate(name="Engineering", code=code)

    assert student_error.value.errors()[0]["loc"] == ("college_code",)
    assert college_error.value.errors()[0]["loc"] == ("code",)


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
