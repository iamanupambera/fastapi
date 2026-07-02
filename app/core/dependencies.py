"""
Dependency injection module.

Equivalent to NestJS: DI Container / Module providers
Uses FastAPI's Depends() system for clean dependency injection.
Injects database sessions, repositories, and services per request.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.services.task_service import TaskService
from app.services.user_service import UserService


def get_user_repository(session: AsyncSession = Depends(get_db)) -> UserRepository:
    """Injects UserRepository with active database session."""
    return UserRepository(session)


def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
) -> UserService:
    """Injects UserService with repository dependency."""
    return UserService(repository)


def get_task_repository(session: AsyncSession = Depends(get_db)) -> TaskRepository:
    """Injects TaskRepository with active database session."""
    return TaskRepository(session)


def get_task_service(
    repository: TaskRepository = Depends(get_task_repository),
) -> TaskService:
    """Injects TaskService with repository dependency."""
    return TaskService(repository)
