from typing import List
from sqlalchemy import select, case
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.repository import AsyncBaseRepository
from app.achievements.models import StudentAchievement


class AchievementRepository(AsyncBaseRepository[StudentAchievement]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, StudentAchievement)

    async def get_all(self, skip: int = 0, limit: int = 1000) -> List[StudentAchievement]:
        stmt = (
            select(StudentAchievement)
            .filter(StudentAchievement.deleted_at.is_(None))
            .order_by(
                case((StudentAchievement.sort_order > 0, 0), else_=1).asc(),
                StudentAchievement.sort_order.asc(),
                StudentAchievement.created_at.asc(),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
