"""API v1 router — aggregates all sub-routers."""
from __future__ import annotations

from fastapi import APIRouter

from app.adapters.api.v1.auth import router as auth_router
from app.adapters.api.v1.items import router as items_router
from app.adapters.api.v1.ocr import router as ocr_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(items_router)
api_v1_router.include_router(ocr_router)
