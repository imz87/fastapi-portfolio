import sqlite3
from unittest.mock import Mock

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import DuplicateError, insert


def test_insert_rolls_back_and_translates_a_unique_constraint_error():
    session = Mock(spec=Session)
    cause = sqlite3.IntegrityError("UNIQUE constraint failed")
    cause.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_UNIQUE
    error = IntegrityError(None, None, cause)
    session.commit.side_effect = error

    with pytest.raises(DuplicateError) as raised:
        insert(session, object())

    assert raised.value.__cause__ is error
    session.rollback.assert_called_once_with()


def test_insert_rolls_back_without_translating_non_duplicate_integrity_error():
    session = Mock(spec=Session)
    cause = sqlite3.IntegrityError("NOT NULL constraint failed")
    cause.sqlite_errorcode = sqlite3.SQLITE_CONSTRAINT_NOTNULL
    error = IntegrityError(None, None, cause)
    session.commit.side_effect = error

    with pytest.raises(IntegrityError) as raised:
        insert(session, object())

    assert raised.value is error
    session.rollback.assert_called_once_with()
