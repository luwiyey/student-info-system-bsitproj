from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base  # ✅ Updated import for SQLAlchemy 2.0

Base = declarative_base()

class Student(Base):
    __tablename__ = "students"

    id = Column(String(10), primary_key=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    course = Column(String(100), nullable=False)
    year_level = Column(Integer, nullable=False)
    email = Column(String(120), nullable=True)

    def to_dict(self):
        """Convert the Student object into a dictionary."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "course": self.course,
            "year_level": self.year_level,
            "email": self.email
        }

    def __repr__(self):
        """Readable representation for debugging."""
        return f"<Student(id='{self.id}', name='{self.first_name} {self.last_name}', course='{self.course}', year={self.year_level})>"
