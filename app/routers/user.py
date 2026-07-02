from fastapi import APIRouter, Depends, Query, status

from app.common.response import ApiResponse, PaginatedApiResponse, PaginationMeta
from app.core.dependencies import get_user_service
from app.schemas.user import CreateUser, UpdateUser
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=PaginatedApiResponse, summary="List all users (paginated)")
async def get_all_users(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    service: UserService = Depends(get_user_service),
):
    all_users = await service.get_all_users()
    total = len(all_users)
    total_pages = (total + limit - 1) // limit if total > 0 else 0

    # Slice for pagination
    start = (page - 1) * limit
    end = start + limit
    paginated_users = all_users[start:end]

    return PaginatedApiResponse(
        status_code=status.HTTP_200_OK,
        message="Users retrieved successfully",
        data=[user.to_dict() for user in paginated_users],
        pagination=PaginationMeta(
            page=page,
            limit=limit,
            total=total,
            total_pages=total_pages,
        ),
    )


@router.get("/{user_id}", response_model=ApiResponse, summary="Get a user by ID")
async def get_user(user_id: str, service: UserService = Depends(get_user_service)):
    user = await service.get_user_by_id(user_id)
    return ApiResponse(
        status_code=status.HTTP_200_OK,
        message="User retrieved successfully",
        data=user.to_dict(),
    )


@router.post(
    "/",
    response_model=ApiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
)
async def create_user(data: CreateUser, service: UserService = Depends(get_user_service)):
    user = await service.create_user(data)
    return ApiResponse(
        status_code=status.HTTP_201_CREATED,
        message="User created successfully",
        data=user.to_dict(),
    )


@router.put("/{user_id}", response_model=ApiResponse, summary="Update a user")
async def update_user(
    user_id: str, data: UpdateUser, service: UserService = Depends(get_user_service)
):
    user = await service.update_user(user_id, data)
    return ApiResponse(
        status_code=status.HTTP_200_OK,
        message="User updated successfully",
        data=user.to_dict(),
    )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user",
)
async def delete_user(user_id: str, service: UserService = Depends(get_user_service)):
    await service.delete_user(user_id)
