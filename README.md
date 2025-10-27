# Student Information System — v1.0.0
**Repository:** github.com/luwiyey/student-info-system-bsitproj
**Deployment target:** Render (single web service hosting both backend and frontend)

This release is a production-like Student Information System showcasing:
- Flask REST API with JWT admin auth
- SQLite persistence via SQLAlchemy (switchable, JSON fallback supported)
- Combined frontend (Tailwind + Chart.js) served by Flask
- CSV import/export and bulk upload
- Analytics endpoints and plain-language analytics summary ("AI-style")
- Dockerfile for single-image deploy to Render
- Docker Compose for local development
- GitHub Actions CI that runs tests, builds image, and creates release tags
- Fillable PDF submission form and grading checklist for instructors

## Quickstart (local)
1. Clone repo
```bash
git clone https://github.com/luwiyey/student-info-system-bsitproj.git
cd student-info-system-bsitproj
```
2. Using Makefile
```bash
make build    # build docker image locally
make run      # run locally without docker (requires python deps)
make docker-up # run docker-compose
```
3. Run without docker (local python)
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=api.src.api.app
export FLASK_ENV=development
python -m api.src.api.app
# then open http://localhost:5000
```

## Deployment to Render (recommended)
1. Create a new Web Service on Render and connect to this repository.
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `gunicorn api.src.api.app:app --bind 0.0.0.0:$PORT`
4. Set environment variables on Render:
   - `JWT_SECRET` (strong secret)
   - `ADMIN_USER` (default: admin)
   - `ADMIN_PASS` (default: ChangeThis123)
5. Deploy and visit the provided URL

## API endpoints (protected with Bearer token after /api/login)
- POST /api/login {username,password} -> {token}
- GET /api/students
- GET /api/students/<id>
- POST /api/students
- PUT /api/students/<id>
- DELETE /api/students/<id>
- POST /api/import_csv (multipart/form-data file)
- GET /api/export_csv
- GET /api/analytics (json with analytics and summary)

## CI/CD and release tags
Push to `main` triggers CI which runs tests, builds docker image, and creates a release tag `v*` on successful merge.

---
For full developer notes, grading checklist, and instructions see `grading_checklist.md` and `docs/`.
