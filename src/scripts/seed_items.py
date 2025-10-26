from pathlib import Path
import sqlite3, csv, sys

DB_PATH   = Path("items.db")                 # 生成在 src/items.db
SCHEMA    = Path("app/schema.sql")           # 存在就执行，不存在也不报错
DATA_PATH = Path("data/seed_items.csv")      # 你已经移动到 src/data/ 的 csv

def main():
    print("[seed] starting...")
    if not DATA_PATH.exists():
        print("data/seed_items.csv not found"); sys.exit(1)

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    if SCHEMA.exists():
        cur.executescript(SCHEMA.read_text(encoding="utf-8"))

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    cur.execute("DELETE FROM items")
    for r in rows:
        cur.execute(
            """INSERT INTO items(category,name,color,brand,price,material,style_tags,season,image_url,buy_link)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (r["category"], r["name"], r["color"], r["brand"], float(r["price"]),
             r["material"], r["style_tags"], r["season"], r["image_url"], r["buy_link"])
        )
    con.commit()

    print(f"[seed] Inserted: {len(rows)}")
    for row in cur.execute("SELECT id, category, name, color, brand, price FROM items ORDER BY id LIMIT 3"):
        print("[sample]", row)
    con.close()

if __name__ == "__main__":
    main()


