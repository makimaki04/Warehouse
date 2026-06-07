from fastapi import APIRouter

from app.api.routes import issues, receipts, stocks

api_router = APIRouter()
api_router.include_router(receipts.router)
api_router.include_router(issues.router)
api_router.include_router(stocks.router)
