DROP TABLE IF EXISTS items;
CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category TEXT NOT NULL CHECK (category IN ('TOP','BOTTOM','OUTER','SHOES','ACCESSORY')),
  name TEXT NOT NULL,
  color TEXT,
  brand TEXT,
  price REAL,
  material TEXT,
  style_tags TEXT,
  season TEXT,
  image_url TEXT,
  buy_link TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_items_category ON items(category);
CREATE INDEX IF NOT EXISTS idx_items_color    ON items(color);
CREATE INDEX IF NOT EXISTS idx_items_brand    ON items(brand);
CREATE INDEX IF NOT EXISTS idx_items_price    ON items(price);

