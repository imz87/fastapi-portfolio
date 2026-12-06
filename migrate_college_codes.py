from sqlalchemy import inspect
from sqlalchemy.engine import Connection, Engine

from db import engine
from models import Base


def _require_empty(connection: Connection, table_name: str) -> None:
    has_rows = connection.exec_driver_sql(f"SELECT 1 FROM {table_name} LIMIT 1").first()
    if has_rows is not None:
        raise RuntimeError(
            f"The legacy {table_name} table has data. Backfill college codes and "
            "student college assignments before upgrading. No changes were saved."
        )


def migrate_college_codes(database: Engine) -> None:
    with database.begin() as connection:
        connection.exec_driver_sql("BEGIN")
        Base.metadata.create_all(bind=connection)
        inspector = inspect(connection)
        college_columns = {
            column["name"] for column in inspector.get_columns("college")
        }
        student_columns = {
            column["name"] for column in inspector.get_columns("student")
        }

        if "code" not in college_columns:
            _require_empty(connection, "college")
            connection.exec_driver_sql(
                "ALTER TABLE college ADD COLUMN code VARCHAR NOT NULL"
            )
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX ix_college_code ON college (code)"
            )

        if "college_id" not in student_columns:
            _require_empty(connection, "student")
            connection.exec_driver_sql(
                "ALTER TABLE student ADD COLUMN college_id INTEGER NOT NULL REFERENCES college (id)"
            )


if __name__ == "__main__":
    migrate_college_codes(engine)
    print("College code schema is up to date.")
