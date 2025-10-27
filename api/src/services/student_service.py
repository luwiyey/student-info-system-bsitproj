import os, csv, json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from api.src.models.student import Student, Base
from api.src.utils.logger import setup_logger


class StudentService:
    def __init__(
        self,
        db_url="sqlite:///api/data/students.db",
        json_file="api/data/students.json",
        log_file="api/logs/app.log",
        id_prefix="S",
    ):
        os.makedirs(os.path.dirname(json_file), exist_ok=True)
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        self.logger = setup_logger(log_file)
        self.json_file = json_file
        self.id_prefix = id_prefix

        # SQLAlchemy setup
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.Session = sessionmaker(bind=self.engine)

        # 🧹 Recreate tables for test databases to ensure fresh runs
        if "test_" in db_url:
            Base.metadata.drop_all(self.engine)
            Base.metadata.create_all(self.engine)
        else:
            Base.metadata.create_all(self.engine)

        # Ensure JSON file exists
        if not os.path.exists(self.json_file):
            with open(self.json_file, "w", encoding="utf-8") as f:
                json.dump([], f)

    # ----------------------------------------------------------------------

    def close(self):
        """Safely close session and engine (for Windows file locks)."""
        try:
            if hasattr(self, "Session"):
                session = self.Session()
                session.close()
            if hasattr(self, "engine"):
                self.engine.dispose()
        except Exception as e:
            self.logger.warning(f"Error closing connections: {e}")

    # ----------------------------------------------------------------------

    def _generate_id(self):
        session = self.Session()
        try:
            last = session.query(Student).order_by(Student.id.desc()).first()
            if not last:
                return f"{self.id_prefix}001"
            num = int(last.id.lstrip(self.id_prefix)) + 1
            return f"{self.id_prefix}{num:03d}"
        finally:
            session.close()

    # ----------------------------------------------------------------------

    def add_student(self, first_name, last_name, course, year_level, email=None):
        if not first_name or not last_name or not course:
            raise ValueError("Missing required fields")

        sid = self._generate_id()
        s = Student(
            id=sid,
            first_name=first_name,
            last_name=last_name,
            course=course,
            year_level=int(year_level),
            email=email,
        )

        session = self.Session()
        session.add(s)
        session.commit()
        session.refresh(s)
        self.logger.info(f"Added student {s.id}")
        session.close()
        return s

    # ----------------------------------------------------------------------

    def get_all(self):
        session = self.Session()
        rows = session.query(Student).all()
        session.close()
        return rows

    # ----------------------------------------------------------------------

    def find_by_id(self, sid):
        session = self.Session()
        r = session.query(Student).filter_by(id=sid).first()
        session.close()
        return r

    # ----------------------------------------------------------------------

    def find_by_name(self, q):
        q = f"%{q.strip().lower()}%"
        session = self.Session()
        res = session.query(Student).filter(
            (Student.first_name.ilike(q)) | (Student.last_name.ilike(q))
        ).all()
        session.close()
        return res

    # ----------------------------------------------------------------------

    def update_student(self, sid, **kwargs):
        session = self.Session()
        r = session.query(Student).filter_by(id=sid).first()
        if not r:
            session.close()
            return None

        for k, v in kwargs.items():
            if v is not None and hasattr(r, k):
                setattr(r, k, v)

        session.commit()
        session.close()
        self.logger.info(f"Updated {sid}")
        return r

    # ----------------------------------------------------------------------

    def delete_student(self, sid):
        session = self.Session()
        r = session.query(Student).filter_by(id=sid).first()
        if not r:
            session.close()
            return False

        session.delete(r)
        session.commit()
        session.close()
        self.logger.info(f"Deleted {sid}")
        return True

    # ----------------------------------------------------------------------

    def import_csv(self, csv_path):
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    self.add_student(
                        row.get("first_name"),
                        row.get("last_name"),
                        row.get("course"),
                        row.get("year_level"),
                        row.get("email"),
                    )
                except Exception:
                    self.logger.warning("Skipping invalid row")
        return True

    # ----------------------------------------------------------------------

    def export_csv(self, csv_path):
        rows = self.get_all()
        if not rows:
            return False

        keys = ["id", "first_name", "last_name", "course", "year_level", "email"]
        os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)

        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in rows:
                writer.writerow(r.to_dict())

        self.logger.info(f"Exported to {csv_path}")
        return True

    # ----------------------------------------------------------------------

    def analytics(self):
        rows = self.get_all()
        total = len(rows)
        by_course = {}
        year_levels = []

        for r in rows:
            by_course[r.course] = by_course.get(r.course, 0) + 1
            year_levels.append(r.year_level)

        avg_year = sum(year_levels) / len(year_levels) if year_levels else 0
        top_course = max(by_course.items(), key=lambda x: x[1])[0] if by_course else None

        summary = (
            f"Total students: {total}. "
            + (f"Largest course: {top_course} with {by_course[top_course]} students. " if top_course else "")
            + (f"Average year level: {avg_year:.2f}." if year_levels else "")
        )

        return {
            "total": total,
            "by_course": by_course,
            "average_year_level": avg_year,
            "summary": summary,
        }
