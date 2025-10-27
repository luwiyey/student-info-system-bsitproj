import os
import pytest
from api.src.services.student_service import StudentService

@pytest.fixture
def svc():
    """Creates a fresh StudentService instance for analytics testing."""
    test_db = "sqlite:///api/data/test_students_analytics.db"
    test_json = "api/data/test_students_analytics.json"
    log = "api/logs/test_analytics.log"

    # Ensure directories exist
    os.makedirs("api/data", exist_ok=True)
    os.makedirs("api/logs", exist_ok=True)

    # Initialize service
    service = StudentService(db_url=test_db, json_file=test_json, log_file=log)

    # Yield to test, then cleanup
    yield service

    # --- Cleanup after tests ---
    # Close DB connections if possible
    if hasattr(service, "engine"):
        try:
            service.engine.dispose()
        except Exception:
            pass

    if hasattr(service, "session"):
        try:
            service.session.close()
        except Exception:
            pass

    # Remove temporary files
    if os.path.exists(test_json):
        try:
            os.remove(test_json)
        except PermissionError:
            pass

    db_path = test_db.replace("sqlite:///", "")
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            pass


def test_analytics_summary(svc):
    """Test that analytics produces correct summaries."""
    svc.add_student("Anna", "Cruz", "BSIT", 1)
    svc.add_student("Leo", "Tan", "BSCS", 2)
    svc.add_student("Mara", "Dela Cruz", "BSIT", 3)

    data = svc.analytics()

    assert data["total"] == 3
    assert "BSIT" in data["by_course"]
    assert isinstance(data["average_year_level"], float)
    assert "Total students:" in data["summary"]
    assert "Largest course:" in data["summary"]
    assert "Average year level:" in data["summary"]


def test_analytics_empty(svc):
    """Test analytics when no students exist."""
    data = svc.analytics()

    assert data["total"] == 0
    assert data["by_course"] == {}
    assert data["average_year_level"] == 0
    assert "Total students: 0" in data["summary"]
