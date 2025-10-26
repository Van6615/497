import csv
from pathlib import Path
from sqlalchemy.orm import Session
from app.db import engine
from app.models import Base, Item

# For SQLite quick start; with MySQL you can run schema.sql manually.
Base.metadata.create_all(bind=engine)

def main():
    data_path = Path("data/seed_items.csv")
    if not data_path.exists():
        print("data/seed_items.csv not found")
        return

    with Session(engine) as db, data_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        for r in rows:
            item = Item(
                name=r.get("name","").strip(),
                category=r.get("category","").strip(),
                color=r.get("color","") or None,
                material=r.get("material","") or None,
                style_tags=r.get("style_tags","") or None,
                season=r.get("season","") or None,
                image_url=r.get("image_url","") or None,
                buy_link=r.get("buy_link","") or None,
            )
            db.add(item)
        db.commit()
        print(f"Imported {len(rows)} items.")
        sample = db.query(Item).order_by(Item.id.desc()).limit(3).all()
        for it in sample:
            print(f"- #{it.id} {it.name} [{it.category}] {it.color} tags={it.style_tags}")

if __name__ == "__main__":
    main()
