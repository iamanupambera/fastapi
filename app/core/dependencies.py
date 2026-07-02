"""
Dependency injection module.

Equivalent to NestJS: DI Container / Module providers
Uses FastAPI's Depends() system for clean dependency injection.
Replaces module-level singletons with injectable dependencies.
"""

from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService
from functools import lru_cache

from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService


@lru_cache
def get_user_repository() -> UserRepository:
    """Singleton UserRepository — injected via Depends()."""
    return UserRepository()


def get_user_service() -> UserService:
    """UserService with injected repository — mirrors NestJS constructor injection."""
    return UserService(get_user_repository())

def get_task_repository() -> TaskRepository:
    return TaskRepository()

def get_task_service() -> TaskService:
    return TaskService(get_task_repository())
