import uuid
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.achievements.repository import AchievementRepository
from app.achievements.schemas import (
    StudentAchievementCreate,
    StudentAchievementUpdate,
    AchievementReorderItem,
)
from app.achievements.models import StudentAchievement


def _try_uuid(val: Optional[str]) -> Optional[uuid.UUID]:
    if not val:
        return None
    try:
        return uuid.UUID(str(val).strip())
    except (ValueError, AttributeError):
        return None


class AchievementService:
    def __init__(self, db: AsyncSession):
        self.repo = AchievementRepository(db)

    async def get_all(self) -> List[StudentAchievement]:
        return await self.repo.get_all()

    async def get_by_id(self, achievement_id: uuid.UUID) -> StudentAchievement:
        item = await self.repo.get_by_id(achievement_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Achievement not found",
            )
        return item

    async def create(
        self, payload: StudentAchievementCreate, user_id: uuid.UUID
    ) -> StudentAchievement:
        data = payload.model_dump()
        desired_order = data.get("sort_order") or 0
        if desired_order > 0:
            stmt = select(StudentAchievement).filter(
                StudentAchievement.deleted_at.is_(None),
                StudentAchievement.sort_order >= desired_order,
            )
            if payload.category:
                stmt = stmt.filter(StudentAchievement.category == payload.category)
            res = await self.repo.db.execute(stmt)
            for existing in res.scalars().all():
                existing.sort_order = (existing.sort_order or 0) + 1
                self.repo.db.add(existing)
        else:
            data["sort_order"] = 0
        return await self.repo.create(data, user_id=user_id)

    async def update(
        self,
        achievement_id: uuid.UUID,
        payload: StudentAchievementUpdate,
        user_id: uuid.UUID,
    ) -> StudentAchievement:
        item = await self.get_by_id(achievement_id)
        return await self.repo.update(
            item, payload.model_dump(exclude_unset=True), user_id=user_id
        )

    async def reorder(
        self, items: List[AchievementReorderItem], user_id: uuid.UUID
    ) -> List[StudentAchievement]:
        """Persist custom display order for achievements, creating rows for defaults if needed."""
        existing_rows = await self.repo.get_all(limit=5000)
        by_uuid = {str(r.id).lower(): r for r in existing_rows}
        by_ext = {
            r.external_id.strip().lower(): r
            for r in existing_rows
            if r.external_id
        }
        by_title = {
            r.title.strip().lower(): r for r in existing_rows if r.title
        }
        by_name_cat = {
            (r.student_name.strip().lower(), (r.category or "").strip().lower()): r
            for r in existing_rows
            if r.student_name
        }

        uid = self.repo._parse_uuid(user_id)

        for entry in items:
            row: Optional[StudentAchievement] = None
            id_str = (entry.id or "").strip().lower()
            ext_str = (entry.external_id or "").strip().lower()
            title_str = (entry.title or "").strip().lower()
            name_str = (entry.student_name or "").strip().lower()
            cat_str = (entry.category or "").strip().lower()

            if id_str and id_str in by_uuid:
                row = by_uuid[id_str]
            elif ext_str and ext_str in by_ext:
                row = by_ext[ext_str]
            elif id_str and id_str in by_ext:
                row = by_ext[id_str]
            elif title_str and title_str in by_title:
                row = by_title[title_str]
            elif name_str and (name_str, cat_str) in by_name_cat:
                row = by_name_cat[(name_str, cat_str)]

            if row is not None:
                row.sort_order = entry.sort_order
                if entry.external_id and not row.external_id:
                    row.external_id = entry.external_id
                elif entry.id and not _try_uuid(entry.id) and not row.external_id:
                    row.external_id = entry.id
                if entry.category and not row.category:
                    row.category = entry.category
                if entry.student_name and not row.student_name:
                    row.student_name = entry.student_name
                if entry.grade and not row.grade:
                    row.grade = entry.grade
                if entry.score and not row.score:
                    row.score = entry.score
                if entry.stream and not row.stream:
                    row.stream = entry.stream
                if entry.award and not row.award:
                    row.award = entry.award
                if entry.year and not row.year:
                    row.year = entry.year
                if entry.image and not row.image:
                    row.image = entry.image
                if uid:
                    row.updated_by = uid
                self.repo.db.add(row)
            else:
                resolved_ext = entry.external_id or (
                    entry.id if entry.id and not _try_uuid(entry.id) else None
                )
                new_row = StudentAchievement(
                    title=entry.title,
                    description=entry.description,
                    image=entry.image,
                    category=entry.category,
                    student_name=entry.student_name,
                    grade=entry.grade,
                    score=entry.score,
                    stream=entry.stream,
                    award=entry.award,
                    year=entry.year,
                    external_id=resolved_ext,
                    sort_order=entry.sort_order,
                    created_by=uid,
                    updated_by=uid,
                )
                self.repo.db.add(new_row)
                if resolved_ext:
                    by_ext[resolved_ext.lower()] = new_row
                if title_str:
                    by_title[title_str] = new_row
                if name_str:
                    by_name_cat[(name_str, cat_str)] = new_row

        await self.repo.db.commit()
        return await self.get_all()

    async def delete(self, achievement_id: uuid.UUID, user_id: uuid.UUID):
        item = await self.get_by_id(achievement_id)
        await self.repo.soft_delete(item, user_id=user_id)
        return {"success": True, "message": "Achievement deleted successfully"}
