from fastapi import APIRouter

from app.common.response import ApiResponse
from app.core.health import health

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=ApiResponse, summary="Health check")
def health_check():
    return ApiResponse(
        status_code=200,
        message="Service is healthy",
        data=health(),
    )
