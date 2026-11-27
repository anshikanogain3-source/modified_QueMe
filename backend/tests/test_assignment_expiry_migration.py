import importlib.util
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations


MIGRATION_PATH = Path(__file__).resolve().parents[1] / "migrations/versions/20261119_assignment_expiry_notifications.py"
SPEC = importlib.util.spec_from_file_location("assignment_expiry_migration", MIGRATION_PATH)
MIGRATION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MIGRATION)


class AssignmentExpiryMigrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "migration.sqlite"
        self.engine = sa.create_engine(f"sqlite:///{self.path}")
        with self.engine.begin() as connection:
            connection.exec_driver_sql("CREATE TABLE users (user_id INTEGER PRIMARY KEY)")
            connection.exec_driver_sql(
                "CREATE TABLE interviews (interview_id INTEGER PRIMARY KEY, scheduled_at DATETIME, created_at DATETIME)"
            )

    def tearDown(self):
        self.engine.dispose()
        self.temp.cleanup()

    def run_upgrade(self):
        with self.engine.begin() as connection:
            with Operations.context(MigrationContext.configure(connection)):
                MIGRATION.upgrade()

    def test_parses_datetime_objects_iso_and_sqlite_values_with_conventions(self):
        expected = datetime(2026, 11, 19, 18, 30)
        self.assertEqual(MIGRATION._expiry_for_row("2026-11-19 23:00:00.000000", None), expected)
        self.assertEqual(MIGRATION._expiry_for_row(datetime(2026, 11, 19, 23, 0), None), expected)
        self.assertEqual(MIGRATION._expiry_for_row("2026-11-19T23:00:00+05:30", None), expected)
        # Naive created_at is UTC in this application; schedule values are local India time.
        self.assertEqual(
            MIGRATION._expiry_for_row(None, "2026-11-19 20:00:00"),
            datetime(2026, 11, 20, 18, 30),
        )
        self.assertIsNone(MIGRATION._expiry_for_row(None, None))

    def test_backfills_existing_assignments_and_can_be_rerun(self):
        with self.engine.begin() as connection:
            connection.exec_driver_sql(
                "INSERT INTO interviews VALUES "
                "(1, '2026-11-19 23:00:00.000000', '2026-11-19 10:00:00'), "
                "(2, NULL, '2026-11-19 20:00:00'), "
                "(3, '2026-11-19T23:00:00+05:30', '2026-11-19 10:00:00'), "
                "(4, NULL, NULL)"
            )
            connection.exec_driver_sql("INSERT INTO users VALUES (1)")
        self.run_upgrade()
        self.run_upgrade()
        with self.engine.connect() as connection:
            rows = connection.exec_driver_sql(
                "SELECT interview_id, expires_at FROM interviews ORDER BY interview_id"
            ).all()
            self.assertEqual(datetime.fromisoformat(rows[0][1]), datetime(2026, 11, 19, 18, 30))
            self.assertEqual(datetime.fromisoformat(rows[1][1]), datetime(2026, 11, 20, 18, 30))
            self.assertEqual(datetime.fromisoformat(rows[2][1]), datetime(2026, 11, 19, 18, 30))
            self.assertIsNone(rows[3][1])
            inspector = sa.inspect(connection)
            self.assertTrue(inspector.has_table("assignment_notifications"))
            unique = [tuple(item["column_names"]) for item in inspector.get_unique_constraints("assignment_notifications")]
            self.assertIn(("assignment_id", "notification_type"), unique)
            self.assertIn(("status",), [tuple(item["column_names"]) for item in inspector.get_indexes("assignment_notifications")])

    def test_repairs_partial_schema_without_overwriting_existing_expiry_or_records(self):
        with self.engine.begin() as connection:
            connection.exec_driver_sql("ALTER TABLE interviews ADD COLUMN expires_at DATETIME")
            connection.exec_driver_sql(
                "INSERT INTO interviews VALUES (1, '2026-11-19 23:00:00', '2026-11-19 10:00:00', '2030-01-01 00:00:00')"
            )
            connection.exec_driver_sql("INSERT INTO users VALUES (1)")
            connection.exec_driver_sql(
                "CREATE TABLE assignment_notifications ("
                "notification_id INTEGER PRIMARY KEY, assignment_id INTEGER NOT NULL REFERENCES interviews(interview_id), "
                "student_id INTEGER NOT NULL REFERENCES users(user_id), recipient_email VARCHAR(150) NOT NULL, "
                "notification_type VARCHAR(40) NOT NULL, status VARCHAR(20) NOT NULL, attempt_count INTEGER NOT NULL, "
                "last_attempt_at DATETIME, sent_at DATETIME, failure_reason VARCHAR(500), attempt_history JSON NOT NULL, "
                "created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)"
            )
            connection.exec_driver_sql(
                "INSERT INTO assignment_notifications VALUES (1, 1, 1, 's@example.test', 'ASSIGNMENT', 'SENT', 1, NULL, NULL, NULL, '[]', '2026-11-19', '2026-11-19')"
            )
        self.run_upgrade()
        with self.engine.connect() as connection:
            self.assertEqual(
                connection.exec_driver_sql("SELECT expires_at FROM interviews WHERE interview_id=1").scalar_one(),
                "2030-01-01 00:00:00",
            )
            self.assertEqual(connection.exec_driver_sql("SELECT count(*) FROM assignment_notifications").scalar_one(), 1)
            inspector = sa.inspect(connection)
            unique = [tuple(item["column_names"]) for item in inspector.get_indexes("assignment_notifications") if item.get("unique")]
            self.assertIn(("assignment_id", "notification_type"), unique)
            self.assertIn(("status",), [tuple(item["column_names"]) for item in inspector.get_indexes("assignment_notifications")])


if __name__ == "__main__":
    unittest.main()
