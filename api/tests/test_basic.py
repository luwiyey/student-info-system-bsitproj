from api.src.services.student_service import StudentService
def test_add_find():
    svc = StudentService(db_url="sqlite:///api/data/test_students.db", json_file="api/data/test_students.json", log_file="api/logs/test.log")
    s = svc.add_student("Test","User","BSIT",1,"t@u.com")
    assert svc.find_by_id(s.id) is not None
