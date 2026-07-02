from fastapi import APIRouter, Depends, Query, status

from app.common.response import ApiResponse, PaginatedApiResponse, PaginationMeta
from app.core.dependencies import get_task_service
from app.schemas.task import CreateTask, UpdateTask
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("/", response_model=PaginatedApiResponse, summary="List all tasks (paginated)")
async def get_all_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    service: TaskService = Depends(get_task_service),
):
    all_tasks = await service.get_all_task()
    total = len(all_tasks)
    total_pages = (total + limit - 1) // limit if total > 0 else 0

    # Slice for pagination
    start = (page - 1) * limit
    end = start + limit
    paginated_tasks = all_tasks[start:end]

    return PaginatedApiResponse(
        status_code=status.HTTP_200_OK,
        message="tasks retrieved successfully",
        data=[task.to_dict() for task in paginated_tasks],
        pagination=PaginationMeta(
            page=page,
            limit=limit,
            total=total,
            total_pages=total_pages,
        ),
    )


@router.post(
    "/",
    response_model=ApiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
async def create_task(data: CreateTask, service: TaskService = Depends(get_task_service)):
    task = await service.create(data)
    return ApiResponse(
        status_code=status.HTTP_201_CREATED,
        message="Task created successfully",
        data=task.to_dict(),
    )


@router.get(
    "/{task_id}",
    response_model=ApiResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a task by ID",
)
async def get_task_by_id(task_id: str, service: TaskService = Depends(get_task_service)):
    task = await service.get_by_id(task_id)
    return ApiResponse(
        status_code=status.HTTP_200_OK,
        message="Task retrieved successfully",
        data=task.to_dict(),
    )


@router.put(
    "/{task_id}",
    response_model=ApiResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a task",
)
async def update_task(
    task_id: str, data: UpdateTask, service: TaskService = Depends(get_task_service)
):
    task = await service.update(task_id, data)
    return ApiResponse(
        status_code=status.HTTP_200_OK,
        message="Task updated successfully",
        data=task.to_dict(),
    )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
async def delete_task(task_id: str, service: TaskService = Depends(get_task_service)):
    await service.delete(task_id)
