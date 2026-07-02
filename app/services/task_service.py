from uuid import uuid4

from fastapi import HTTPException, status

from app.models.task import Task
from app.repositories.task_repository import TaskRepository
from app.schemas.task import CreateTask, UpdateTask


class TaskService:
    """Business logic layer for task operations."""

    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def get_all_task(self) -> list[Task]:
        return await self.repository.get_all()

    async def create(self, data: CreateTask) -> Task:
        task_id = str(uuid4())
        task = Task(id=task_id, title=data.title, description=data.description)
        return await self.repository.create(task)

    async def get_by_id(self, task_id: str) -> Task:
        task = await self.repository.get_by_id(task_id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=f"Task with id '{task_id}' not found"
            )
        return task

    async def update(self, task_id: str, data: UpdateTask) -> Task:
        # Ensure task exists
        await self.get_by_id(task_id)

        update_data = data.model_dump(exclude_unset=True)
        task = await self.repository.update(task_id, update_data)
        return task

    async def delete(self, task_id: str) -> None:
        # Ensure task exists
        await self.get_by_id(task_id)
        await self.repository.delete(task_id)
