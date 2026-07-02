from uuid import uuid4

from fastapi import HTTPException, status

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import CreateUser, UpdateUser


class UserService:
    """Business logic layer for user operations."""

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def get_all_users(self) -> list[User]:
        return self.repository.get_all()

    def get_user_by_id(self, user_id: str) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id '{user_id}' not found",
            )
        return user

    def create_user(self, data: CreateUser) -> User:
        # Check for duplicate username
        if self.repository.get_by_username(data.username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Username '{data.username}' already exists",
            )
        # Check for duplicate email
        if self.repository.get_by_email(data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{data.email}' already exists",
            )

        user = User(
            id=str(uuid4()),
            username=data.username,
            email=data.email,
            full_name=data.full_name,
        )
        return self.repository.create(user)

    def update_user(self, user_id: str, data: UpdateUser) -> User:
        # Ensure user exists
        self.get_user_by_id(user_id)

        # Check uniqueness for username if being updated
        if data.username is not None:
            existing = self.repository.get_by_username(data.username)
            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Username '{data.username}' already exists",
                )

        # Check uniqueness for email if being updated
        if data.email is not None:
            existing = self.repository.get_by_email(data.email)
            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Email '{data.email}' already exists",
                )

        update_data = data.model_dump(exclude_unset=True)
        user = self.repository.update(user_id, update_data)
        return user

    def delete_user(self, user_id: str) -> None:
        # Ensure user exists before deleting
        self.get_user_by_id(user_id)
        self.repository.delete(user_id)
