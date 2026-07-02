"""
Standardized API response schemas and pagination.

Equivalent to NestJS: IResponse + PaginationResponse from common/interfaces/index.ts
Wraps all API responses in a consistent structure.
"""

from typing import Any, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponse(BaseModel):
    """Standard response wrapper — every endpoint returns this shape."""

    status_code: int
    message: str
    data: Any = None


class PaginationMeta(BaseModel):
    """Pagination metadata — mirrors NestJS PaginationResponse.pagination."""

    page: int = Field(..., ge=1, description="Current page number")
    limit: int = Field(..., ge=1, le=100, description="Items per page")
    total: int = Field(..., ge=0, description="Total number of items")
    total_pages: int = Field(..., ge=0, description="Total number of pages")


class PaginatedApiResponse(BaseModel):
    """Paginated response wrapper — used for list endpoints with pagination."""

    status_code: int
    message: str
    data: Any = None
    pagination: PaginationMeta | None = None


class PaginationParams(BaseModel):
    """Query parameters for pagination — use as a dependency."""

    page: int = Field(1, ge=1, description="Page number")
    limit: int = Field(10, ge=1, le=100, description="Items per page")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit
