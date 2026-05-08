"""Items router — FastAPI adapter for Item use cases."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, Query, status

from app.adapters.api.v1.dependencies import ItemUseCasesDep
from app.adapters.api.v1.schemas.item_schema import (
    ItemCreate,
    ItemResponse,
    ItemUpdate,
    PaginatedItemsResponse,
)
from app.use_cases.item_use_cases import CreateItemCommand, UpdateItemCommand

router = APIRouter(prefix="/items", tags=["Items"])


@router.get(
    "/",
    response_model=PaginatedItemsResponse,
    summary="List all items",
    description="Returns a paginated list of active items.",
)
async def list_items(
    use_cases: ItemUseCasesDep,
    skip: int = Query(default=0, ge=0, description="Number of records to skip"),
    limit: int = Query(default=20, ge=1, le=100, description="Maximum records to return"),
) -> PaginatedItemsResponse:
    items = await use_cases.list_items(skip=skip, limit=limit)
    return PaginatedItemsResponse(
        total=len(items),
        skip=skip,
        limit=limit,
        items=[ItemResponse.model_validate(item.__dict__) for item in items],
    )


@router.post(
    "/",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new item",
)
async def create_item(payload: ItemCreate, use_cases: ItemUseCasesDep) -> ItemResponse:
    item = await use_cases.create_item(
        CreateItemCommand(title=payload.title, description=payload.description)
    )
    return ItemResponse.model_validate(item.__dict__)


@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Get a single item by ID",
)
async def get_item(item_id: uuid.UUID, use_cases: ItemUseCasesDep) -> ItemResponse:
    try:
        item = await use_cases.get_item(item_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ItemResponse.model_validate(item.__dict__)


@router.patch(
    "/{item_id}",
    response_model=ItemResponse,
    summary="Partially update an item",
)
async def update_item(
    item_id: uuid.UUID, payload: ItemUpdate, use_cases: ItemUseCasesDep
) -> ItemResponse:
    try:
        item = await use_cases.update_item(
            UpdateItemCommand(
                item_id=item_id,
                title=payload.title,
                description=payload.description,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ItemResponse.model_validate(item.__dict__)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an item",
)
async def delete_item(item_id: uuid.UUID, use_cases: ItemUseCasesDep) -> None:
    try:
        await use_cases.delete_item(item_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
