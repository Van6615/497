import json
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models import Item

def load_synonyms() -> Dict[str, List[str]]:
    p = Path(__file__).resolve().parents[2] / "data" / "items_synonyms.json"
    if not p.exists():
        return {}
    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return {k.lower(): [x.lower() for x in v] for k, v in data.items()}

SYN_MAP = load_synonyms()

def expand_query_terms(q: Optional[str]) -> Tuple[List[str], List[str]]:
    if not q:
        return [], []
    base = {t.strip().lower() for t in q.split() if t.strip()}
    expanded = set(base)
    used = set()
    for t in list(base):
        if t in SYN_MAP:
            for syn in SYN_MAP[t]:
                if syn not in expanded:
                    expanded.add(syn)
                    used.add(syn)
    return list(expanded), sorted(list(used))

def search_items(
    db: Session,
    q: Optional[str],
    category: Optional[str],
    color: Optional[str],
    page: int = 1,
    page_size: int = 20
) -> Dict[str, Any]:
    terms, used_syns = expand_query_terms(q)

    stmt = select(Item)
    if terms:
        like_exprs = []
        for t in terms:
            like = f"%{t}%"
            like_exprs.append(Item.name.ilike(like))
            like_exprs.append(Item.style_tags.ilike(like))
        stmt = stmt.where(or_(*like_exprs))

    if category:
        stmt = stmt.where(Item.category == category)
    if color:
        stmt = stmt.where(Item.color == color)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar_one()

    stmt = stmt.order_by(Item.id.desc()).limit(page_size).offset((page - 1) * page_size)
    rows = db.execute(stmt).scalars().all()

    items = []
    for it in rows:
        items.append({
            "id": it.id,
            "name": it.name,
            "category": it.category,
            "color": it.color,
            "material": it.material,
            "style_tags": [s.strip() for s in (it.style_tags or "").split(",") if s.strip()],
            "season": it.season,
            "image_url": it.image_url,
            "buy_link": it.buy_link,
        })

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "items": items,
        "used_synonyms": used_syns
    }
