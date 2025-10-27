import os
import csv
import pytest
from api.src.services.student_service import StudentService

@pytest.fixture
def svc():
    """Creates a clean StudentService instance for CSV import/export tests."""
    test_db = "sqlite:///api/data/test_students_io.db"
    test_json = "api/data/test_students_io.json"
    log = "api/logs/test_io.log"

    # Ensure test directories exist
    os.makedirs("api/data", exist_ok=True)
    os.makedirs("api/logs", exist_ok=True)

    # Create a fresh test service
    service = StudentService(db_url=test_db, json_file=test_json, log_file=log)
    yield service

    # --- Cleanup phase ---
    if os.path.exists(test_json):
        os.remove(test_json)

    db_path = test_db.replace("sqlite:///", "")
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            pass  # ignore locked db during teardown

def test_export_csv(svc):
    """Test exporting student data to a CSV file."""
    svc.add_student("Jane", "Doe", "BSIT", 1, "j@d.com")

    path = "api/data/export_test.csv"
    if os.path.exists(path):
        os.remove(path)

    # Perform export
    result = svc.export_csv(path)
    assert result is True
    assert os.path.exists(path)

    # Verify CSV content
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) >= 1
    assert rows[0]["first_name"] == "Jane"
    assert "course" in rows[0]

    os.remove(path)


def test_import_csv(svc):
    """Test importing students from a CSV file."""
    csv_path = "api/data/import_test.csv"
    os.makedirs("api/data", exist_ok=True)

    # Create temporary CSV with one row
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["first_name", "last_name", "course", "year_level", "email"]
        )
        writer.writeheader()
        writer.writerow({
            "first_name": "Jon",
            "last_name": "Snow",
            "course": "BSIT",
            "year_level": "2",
            "email": "js@north.com"
        })

    # Perform import
    svc.import_csv(csv_path)
    all_students = svc.get_all()

    # Validate
    assert len(all_students) > 0
    student = all_students[0]
    assert student.first_name == "Jon"
    assert student.course == "BSIT"

    # Cleanup
    os.remove(csv_path)
