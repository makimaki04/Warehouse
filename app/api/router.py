from fastapi import APIRouter

from app.api.routes import (
    receipts,
    issues,
)

api_router = APIRouter()
api_router.include_router(receipts.router)
api_router.include_router(issues.router)
