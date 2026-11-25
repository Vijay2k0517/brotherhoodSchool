import uuid
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class StudentAchievementBase(BaseModel):
    title: str
    description: Optional[str] = None
    image: Optional[str] = None
    category: Optional[str] = None
    student_name: Optional[str] = None
    grade: Optional[str] = None
    score: Optional[str] = None
    stream: Optional[str] = None
    award: Optional[str] = None
    year: Optional[str] = None
    external_id: Optional[str] = None
    sort_order: Optional[int] = 0


class StudentAchievementCreate(StudentAchievementBase):
    pass


class StudentAchievementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    image: Optional[str] = None
    category: Optional[str] = None
    student_name: Optional[str] = None
    grade: Optional[str] = None
    score: Optional[str] = None
    stream: Optional[str] = None
    award: Optional[str] = None
    year: Optional[str] = None
    external_id: Optional[str] = None
    sort_order: Optional[int] = None


class AchievementReorderItem(BaseModel):
    id: Optional[str] = None
    external_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    image: Optional[str] = None
    category: Optional[str] = None
    student_name: Optional[str] = None
    grade: Optional[str] = None
    score: Optional[str] = None
    stream: Optional[str] = None
    award: Optional[str] = None
    year: Optional[str] = None
    sort_order: int


class AchievementReorderRequest(BaseModel):
    items: List[AchievementReorderItem]


class StudentAchievementOut(StudentAchievementBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None
    is_active: bool

    class Config:
        from_attributes = True
