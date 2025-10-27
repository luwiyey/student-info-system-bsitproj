import os
import pytest
from api.src.services.student_service import StudentService


@pytest.fixture
def fresh_service(tmp_path):
    """
    Creates a clean, temporary StudentService instance for each test.
    Uses pytest's tmp_path for isolated test directories.
    """
    test_db = f"sqlite:///{tmp_path}/test.db"
    test_json = tmp_path / "students.json"
    test_log = tmp_path / "log.txt"

    svc = StudentService(
        db_url=test_db,
        json_file=str(test_json),
        log_file=str(test_log)
    )

    yield svc

    # --- Teardown phase ---
    try:
        # Explicitly close SQLAlchemy engine to release file locks
        if hasattr(svc, "engine"):
            svc.engine.dispose()
    except Exception:
        pass

    # Clean up temp files
    if test_json.exists():
        test_json.unlink(missing_ok=True)

    db_path = str(tmp_path / "test.db")
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            pass


@pytest.fixture
def analytics_service(tmp_path):
    """
    A dedicated fixture for analytics tests, 
    useful if you want pre-populated data for summaries.
    """
    test_db = f"sqlite:///{tmp_path}/analytics.db"
    test_json = tmp_path / "analytics.json"
    test_log = tmp_path / "analytics.log"

    svc = StudentService(
        db_url=test_db,
        json_file=str(test_json),
        log_file=str(test_log)
    )

    # Optionally pre-populate test data
    svc.add_student("Anna", "Cruz", "BSIT", 1)
    svc.add_student("Leo", "Tan", "BSCS", 2)
    svc.add_student("Mara", "Dela Cruz", "BSIT", 3)

    yield svc

    try:
        if hasattr(svc, "engine"):
            svc.engine.dispose()
    except Exception:
        pass

    if test_json.exists():
        test_json.unlink(missing_ok=True)
    db_path = str(tmp_path / "analytics.db")
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            pass
