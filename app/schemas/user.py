from pydantic import BaseModel, EmailStr, Field


class CreateUser(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["john doe"])
    email: EmailStr = Field(..., examples=["john@example.com"])
    full_name: str | None = Field(None, max_length=100, examples=["John Doe"])


class UpdateUser(BaseModel):
    username: str | None = Field(None, min_length=3, max_length=50, examples=["john doe"])
    email: EmailStr | None = Field(None, examples=["john@example.com"])
    full_name: str | None = Field(None, max_length=100, examples=["John Doe"])


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str | None = None
