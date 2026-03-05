"""
API Routes for Items
Simple search endpoint

Author: Peirui Tang
Date: 2024-11-08
"""

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

# Fixed: Use absolute imports
from app.db import get_db
from app.repositories.item_repository import ItemRepository

router = APIRouter(prefix="/api/items", tags=["items"])


@router.get("/search")
def search(
    q: str | None = Query(default=None, description="Search keyword"),
    category: str | None = None,
    color: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db)
):
    """
    Search for items
    
    Args:
        q: Search keyword
        category: Category filter
        color: Color filter
        page: Page number
        page_size: Items per page
        db: Database session
        
    Returns:
        Search results with items and pagination info
    """
    # Validate pagination
    page = max(page, 1)
    page_size = max(min(page_size, 100), 1)
    
    # Use repository to search
    repo = ItemRepository()
    return repo.search_items(
        db=db,
        q=q,
        category=category,
        color=color,
        page=page,
        page_size=page_size
    )


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get database statistics"""
    from sqlmodel import select, func
    from app.models import Item
    
    # Total count
    statement = select(func.count(Item.id))
    total = db.exec(statement).one()
    
    return {
        "total_items": total,
        "status": "ok"
    }
