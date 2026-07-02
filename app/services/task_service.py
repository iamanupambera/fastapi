from app.schemas.task import UpdateTask
from fastapi import status
from fastapi import HTTPException
from uuid import uuid4
from app.schemas.task import CreateTask
from app.models.task import Task
from app.repositories.task_repository import TaskRepository

class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    def get_all_task(self) -> list[Task]:
        return self.repository.get_all()

    def create(self, data: CreateTask) -> Task:
        id = uuid4()

        task = Task(
            id = id,
            title = data.title,
            description = data.description
        )

        return self.repository.create(task)

    def get_by_id(self, task_id: str) -> Task:
        task = self.repository.get_by_id(task_id)

        if task is None:
            raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = f"Task with id '{task_id}' not found")

        return task

    def update(self, task_id: str, data: UpdateTask) -> Task:
        task = self.repository.get_by_id(task_id)

        if task is None:
            raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = f"Task with id '{task_id}' not found")

        update_data = data.model_dump(exclude_unset=True)
        
        task = self.repository.update(task_id, update_data)
        return task
