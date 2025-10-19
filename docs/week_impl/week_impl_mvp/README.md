# Outfit Product & Matching (MVP, Owner: Peirui Tang)

## Run (Dev)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# If using MySQL:
# 1) CREATE DATABASE outfit_db DEFAULT CHARSET utf8mb4;
# 2) mysql -uroot -p outfit_db < schema.sql
# 3) set DB_URL in .env accordingly

cp .env.example .env
# (SQLite default is fine for quick start)

# Import demo data
python seed_items.py

# Start API
uvicorn app.main:app --reload --port 8000
```

## API Examples
```bash
curl "http://127.0.0.1:8000/api/items/search?q=khaki&page=1&page_size=10"
curl "http://127.0.0.1:8000/api/items/search?category=coat&color=beige&page=1&page_size=5"
```
