from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task


class TaskRepository:
    """SQLAlchemy database data access layer for Task."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[Task]:
        result = await self.session.execute(select(Task))
        return list(result.scalars().all())

    async def get_by_id(self, task_id: str) -> Task | None:
        result = await self.session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()

    async def create(self, task: Task) -> Task:
        self.session.add(task)
        return task

    async def update(self, task_id: str, data: dict) -> Task | None:
        task = await self.get_by_id(task_id)
        if task is None:
            return None

        task.title = data.get("title", task.title)
        task.description = data.get("description", task.description)
        return task

    async def delete(self, task_id: str) -> Task | None:
        task = await self.get_by_id(task_id)
        if task is not None:
            await self.session.delete(task)
            return task
        return None
