"""Task management endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_tasks():
    """List current tasks in the pipeline."""
    # TODO: integrate with task queue
    return {"tasks": [], "total": 0, "status": "not_implemented"}
