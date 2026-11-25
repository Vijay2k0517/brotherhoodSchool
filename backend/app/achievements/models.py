from sqlalchemy import Column, String, Integer
from app.database.base import BaseAuditModel


class StudentAchievement(BaseAuditModel):
    __tablename__ = "student_achievements"

    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    image = Column(String, nullable=True)
    category = Column(String, nullable=True)
    student_name = Column(String, nullable=True)
    grade = Column(String, nullable=True)
    score = Column(String, nullable=True)
    stream = Column(String, nullable=True)
    award = Column(String, nullable=True)
    year = Column(String, nullable=True)
    external_id = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=False, default=0)
