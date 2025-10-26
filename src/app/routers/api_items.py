from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories.item_repository import search_items

router = APIRouter(prefix="/api/items", tags=["items"])

@router.get("/search")
def search(
    q: str | None = Query(default=None, description="关键词（支持同义词扩展）"),
    category: str | None = None,
    color: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db)
):
    page = max(page, 1)
    page_size = max(min(page_size, 100), 1)
    return search_items(db, q, category, color, page, page_size)
