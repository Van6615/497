"""
Product Item Repository - OOP Refactored Version
Handles all product matching and recommendation logic
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models import Item


class SynonymManager:
    """Manages synonym mappings for search term expansion"""
    
    def __init__(self, synonyms_path: Optional[Path] = None):
        """Initialize with optional custom synonyms file path"""
        if synonyms_path is None:
            synonyms_path = Path(__file__).resolve().parents[1] / "data" / "items_synonyms.json"
        
        self.synonyms = self._load_synonyms(synonyms_path)
    
    def _load_synonyms(self, path: Path) -> Dict[str, List[str]]:
        """Load synonym mappings from JSON file"""
        if not path.exists():
            return {}
        
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        return {k.lower(): [x.lower() for x in v] for k, v in data.items()}
    
    def expand_terms(self, query: Optional[str]) -> Tuple[List[str], List[str], List[str]]:
        """
        Expand query terms with synonyms
        
        Returns:
            (base_terms, expanded_terms, used_synonyms)
        """
        if not query:
            return [], [], []
        
        base = {t.strip().lower() for t in query.split() if t.strip()}
        expanded = set(base)
        used = set()
        
        for term in list(base):
            if term in self.synonyms:
                for syn in self.synonyms[term]:
                    if syn not in expanded:
                        expanded.add(syn)
                        used.add(syn)
        
        return sorted(list(base)), sorted(list(expanded)), sorted(list(used))


@dataclass
class MatchResult:
    """Represents a single item match result with scoring details"""
    item: Item
    score: float
    match_details: Dict[str, Any]


class ItemMatcher:
    """Handles item matching logic and scoring"""
    
    # Scoring weights
    WEIGHT_COLOR = 30
    WEIGHT_MATERIAL = 20
    WEIGHT_NAME = 20
    WEIGHT_STYLE = 15
    WEIGHT_USER_PREFERENCE = 10
    
    # Confidence thresholds
    CONFIDENCE_HIGH = 50
    CONFIDENCE_MEDIUM = 30
    
    @staticmethod
    def extract_keywords(text: str) -> List[str]:
        """Extract keywords from text description"""
        keywords = [
            w.strip().lower() 
            for w in text.split() 
            if w.strip() and len(w.strip()) > 2
        ]
        return keywords
    
    def calculate_score(
        self, 
        item: Item, 
        keywords: List[str], 
        user_style_tags: Optional[List[str]] = None
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Calculate match score for an item
        
        Scoring rules:
        - Color match: 30 points
        - Material match: 20 points
        - Name match: 20 points
        - Style tag match: 15 points
        - User preference bonus: 10 points per matched tag
        
        Returns:
            (score, match_details)
        """
        score = 0.0
        details = {
            "color_match": False,
            "material_match": False,
            "style_match": False,
            "name_match": False,
            "keyword_matches": []
        }
        
        for kw in keywords:
            kw_lower = kw.lower()
            
            # Color match
            if item.color and kw_lower in item.color.lower():
                score += self.WEIGHT_COLOR
                details["color_match"] = True
                details["keyword_matches"].append(f"color:{kw}")
            
            # Material match
            elif item.material and kw_lower in item.material.lower():
                score += self.WEIGHT_MATERIAL
                details["material_match"] = True
                details["keyword_matches"].append(f"material:{kw}")
            
            # Name match
            elif kw_lower in item.name.lower():
                score += self.WEIGHT_NAME
                details["name_match"] = True
                details["keyword_matches"].append(f"name:{kw}")
            
            # Style tag match
            elif item.style_tags and kw_lower in item.style_tags.lower():
                score += self.WEIGHT_STYLE
                details["style_match"] = True
                details["keyword_matches"].append(f"style:{kw}")
        
        # User preference bonus
        if user_style_tags and item.style_tags:
            item_styles = [s.strip().lower() for s in item.style_tags.split(",")]
            user_styles = [s.strip().lower() for s in user_style_tags]
            style_overlap = set(item_styles) & set(user_styles)
            
            if style_overlap:
                bonus = len(style_overlap) * self.WEIGHT_USER_PREFERENCE
                score += bonus
                details["style_preference_bonus"] = bonus
                details["matched_styles"] = list(style_overlap)
        
        return score, details
    
    def determine_confidence(self, score: float, has_items: bool) -> str:
        """Determine match confidence level based on score"""
        if not has_items:
            return "none"
        elif score >= self.CONFIDENCE_HIGH:
            return "high"
        elif score >= self.CONFIDENCE_MEDIUM:
            return "medium"
        else:
            return "low"


class ItemRepository:
    """Main repository for item search and recommendation operations"""
    
    def __init__(self, synonym_manager: Optional[SynonymManager] = None):
        """Initialize repository with optional custom synonym manager"""
        self.synonym_manager = synonym_manager or SynonymManager()
        self.matcher = ItemMatcher()
    
    def search_items(
        self,
        db: Session,
        q: Optional[str],
        category: Optional[str] = None,
        color: Optional[str] = None,
        brand: Optional[str] = None,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        page: int = 1,
        page_size: int = 20,
        order_by: str = "created_at_desc"
    ) -> Dict[str, Any]:
        """
        Search items with filters and pagination
        
        Args:
            db: Database session
            q: Search query (supports synonym expansion)
            category: Filter by category
            color: Filter by color
            brand: Filter by brand
            price_min: Minimum price filter
            price_max: Maximum price filter
            page: Page number (starts at 1)
            page_size: Items per page (1-100)
            order_by: Sort order (created_at_desc/asc, price_asc/desc)
        
        Returns:
            Dictionary with items, pagination info, and query metadata
        """
        base_terms, terms, used_syns = self.synonym_manager.expand_terms(q)
        
        stmt = select(Item)
        
        # Apply keyword filters
        if terms:
            like_exprs = []
            for t in terms:
                like = f"%{t}%"
                like_exprs.append(Item.name.ilike(like))
                like_exprs.append(Item.style_tags.ilike(like))
                like_exprs.append(Item.color.ilike(like))
                like_exprs.append(Item.brand.ilike(like))
            stmt = stmt.where(or_(*like_exprs))
        
        # Apply exact filters
        if category:
            stmt = stmt.where(Item.category == category)
        if color:
            stmt = stmt.where(Item.color == color)
        if brand:
            stmt = stmt.where(Item.brand == brand)
        if price_min is not None:
            stmt = stmt.where(Item.price >= price_min)
        if price_max is not None:
            stmt = stmt.where(Item.price <= price_max)
        
        # Apply sorting
        stmt = self._apply_sorting(stmt, order_by)
        
        # Get total count
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = db.execute(count_stmt).scalar_one()
        
        # Apply pagination
        page = max(page, 1)
        page_size = max(min(page_size, 100), 1)
        stmt = stmt.limit(page_size).offset((page - 1) * page_size)
        
        # Execute query
        rows = db.execute(stmt).scalars().all()
        
        # Format results
        items = [self._format_item(it) for it in rows]
        
        return {
            "page": page,
            "page_size": page_size,
            "total": total,
            "items": items,
            "used_synonyms": used_syns,
            "query_terms": terms
        }
    
    def match_concept_to_items(
        self,
        db: Session,
        concept: str,
        category: str,
        top_k: int = 3,
        user_style_tags: Optional[List[str]] = None,
        price_max: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Match a concept description to real items using Top-K recommendation
        
        Args:
            concept: Concept description (e.g., "Black leather jacket")
            category: Item category
            top_k: Number of top matches to return
            user_style_tags: User's style preferences
            price_max: Maximum price constraint
        
        Returns:
            Dictionary with matched items, confidence level, and metadata
        """
        # Extract and expand keywords
        keywords = self.matcher.extract_keywords(concept)
        _, expanded_keywords, _ = self.synonym_manager.expand_terms(" ".join(keywords))
        all_keywords = list(set(keywords + expanded_keywords))
        
        # Build query
        stmt = select(Item).where(Item.category == category)
        
        # Apply price filter
        if price_max:
            stmt = stmt.where(Item.price <= price_max)
        
        # Apply keyword filter
        if all_keywords:
            like_exprs = []
            for kw in all_keywords:
                like = f"%{kw}%"
                like_exprs.append(Item.name.ilike(like))
                like_exprs.append(Item.color.ilike(like))
                like_exprs.append(Item.material.ilike(like))
                like_exprs.append(Item.style_tags.ilike(like))
            stmt = stmt.where(or_(*like_exprs))
        
        # Get candidates
        candidates = db.execute(stmt).scalars().all()
        
        # Score and rank candidates
        scored_items = []
        for item in candidates:
            score, details = self.matcher.calculate_score(item, all_keywords, user_style_tags)
            scored_items.append(MatchResult(item=item, score=score, match_details=details))
        
        # Sort by score and take top-k
        scored_items.sort(key=lambda x: x.score, reverse=True)
        top_matches = scored_items[:top_k]
        
        # Determine confidence
        confidence = self.matcher.determine_confidence(
            top_matches[0].score if top_matches else 0,
            len(top_matches) > 0
        )
        is_conceptual = confidence in ["low", "none"]
        
        # Format results
        matched_items = [
            {
                **self._format_item(match.item),
                "match_score": match.score,
                "match_details": match.match_details
            }
            for match in top_matches
        ]
        
        return {
            "concept": concept,
            "category": category,
            "matched_items": matched_items,
            "is_conceptual": is_conceptual,
            "match_confidence": confidence,
            "total_candidates": len(candidates),
            "keywords_used": all_keywords
        }
    
    def map_outfit_to_items(
        self,
        db: Session,
        outfit_structure: Dict[str, Any],
        user_style_tags: Optional[List[str]] = None,
        price_max: Optional[float] = None,
        items_per_category: int = 3
    ) -> Dict[str, Any]:
        """
        Map a complete conceptual outfit to real items
        
        Args:
            outfit_structure: Dictionary with category -> concept mappings
            user_style_tags: User's style preferences
            price_max: Maximum price per item
            items_per_category: Number of items to return per category
        
        Returns:
            Dictionary with matched items for each category
        """
        result = {}
        
        for category, concept in outfit_structure.items():
            if category == "ACCESSORIES" and isinstance(concept, list):
                # Handle multiple accessories
                accessory_results = []
                for acc_concept in concept:
                    match_result = self.match_concept_to_items(
                        db, acc_concept, "ACCESSORIES",
                        top_k=items_per_category,
                        user_style_tags=user_style_tags,
                        price_max=price_max
                    )
                    accessory_results.append(match_result)
                result[category] = accessory_results
            else:
                # Handle single item categories
                match_result = self.match_concept_to_items(
                    db, concept, category,
                    top_k=items_per_category,
                    user_style_tags=user_style_tags,
                    price_max=price_max
                )
                result[category] = match_result
        
        return result
    
    def _apply_sorting(self, stmt, order_by: str):
        """Apply sorting to query statement"""
        if order_by == "price_asc":
            return stmt.order_by(Item.price.asc().nullslast(), Item.id.desc())
        elif order_by == "price_desc":
            return stmt.order_by(Item.price.desc().nullsfirst(), Item.id.desc())
        elif order_by == "created_at_asc":
            return stmt.order_by(Item.created_at.asc(), Item.id.asc())
        else:  # created_at_desc (default)
            return stmt.order_by(Item.created_at.desc(), Item.id.desc())
    
    def _format_item(self, item: Item) -> Dict[str, Any]:
        """Format item object as dictionary"""
        return {
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "brand": item.brand,
            "price": float(item.price) if item.price else None,
            "color": item.color,
            "material": item.material,
            "style_tags": [s.strip() for s in (item.style_tags or "").split(",") if s.strip()],
            "season": item.season,
            "image_url": item.image_url,
            "buy_link": item.buy_link,
        }


# Factory function for backward compatibility
def create_item_repository(synonym_manager: Optional[SynonymManager] = None) -> ItemRepository:
    """Create and return an ItemRepository instance"""
    return ItemRepository(synonym_manager)


def search_items(
    db: Session,
    q: Optional[str] = None,
    category: Optional[str] = None,
    color: Optional[str] = None,
    page: int = 1,
    page_size: int = 20
) -> Dict[str, Any]:
    """
    Backward compatible wrapper for Gateway (Harry's code)
    
    This function maintains the old function-style interface
    while using the new OOP implementation internally.
    
    Args:
        db: Database session
        q: Search query
        category: Filter by category
        color: Filter by color
        page: Page number
        page_size: Items per page
    
    Returns:
        Dictionary with search results
    
    Note:
        Harry's Gateway imports this as:
        from app.repositories.item_repository import search_items as repo_search_items
    """
    repository = ItemRepository()
    return repository.search_items(
        db=db,
        q=q,
        category=category,
        color=color,
        brand=None,
        price_min=None,
        price_max=None,
        page=page,
        page_size=page_size,
        order_by="created_at_desc"
    )