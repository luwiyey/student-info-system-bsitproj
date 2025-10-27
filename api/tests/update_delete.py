import os
import pytest
from api.src.services.student_service import StudentService

@pytest.fixture
def svc():
    """Create a fresh test database for each test."""
    test_db = "sqlite:///api/data/test_students_update.db"
    test_json = "api/data/test_students_update.json"
    log = "api/logs/test_update.log"
    service = StudentService(db_url=test_db, json_file=test_json, log_file=log)
    yield service
    if os.path.exists(test_json):
        os.remove(test_json)
    db_path = test_db.replace("sqlite:///", "")
    if os.path.exists(db_path):
        os.remove(db_path)

def test_update_student(svc):
    s = svc.add_student("Ana", "Lopez", "BSIT", 2)
    updated = svc.update_student(s.id, course="BSCS", year_level=3)
    assert updated.course == "BSCS"
    assert updated.year_level == 3

def test_delete_student(svc):
    s = svc.add_student("Mark", "Reyes", "BSCpE", 1)
    deleted = svc.delete_student(s.id)
    assert deleted is True
    assert svc.find_by_id(s.id) is None
