# Grading checklist — student-info-system-bsitproj v1.0.0

Map to rubric categories and file locations.

1. Functionality (30)
- CRUD operations: api/src/services/student_service.py (add_student, get_all, find_by_id, update_student, delete_student)
- Data persistence: SQLite database file `api/data/students.db` (SQLAlchemy) and JSON fallback `api/data/students.json`
- UI: frontend/index.html and frontend/app.js (dashboard, CSV import/export, analytics)

2. Cloud Architecture (25)
- Modular design: api/src/models, api/src/services, api/src/utils, frontend
- Config management: api/config/config.json and environment variables support
- Error handling: service layer raises exceptions; API returns JSON errors
- Logging: api/logs/app.log populated by utils/logger

3. GitHub Usage (25)
- Repo structure: root files, api/, frontend/, docs/
- Commit history: use feature branches and descriptive messages
- Branching: main/develop/feature/* recommended
- Documentation: README.md, grading_checklist.md, docs/openapi.json

4. Code Quality (20)
- Readability: SQLAlchemy models, small functions, clear names
- Comments: inline comments and structured code
- Naming: consistent across modules

Bonus (up to +10)
- Unit tests: api/tests/test_basic.py
- CSV import/export: implemented in service and exposed via API
- Search: find_by_name support
- AI-style analytics summary: service.analytics().
