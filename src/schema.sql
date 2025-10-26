CREATE TABLE IF NOT EXISTS items (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(200) NOT NULL,
  category VARCHAR(64) NOT NULL,
  color VARCHAR(64),
  material VARCHAR(64),
  style_tags TEXT,
  season VARCHAR(32),
  image_url VARCHAR(512),
  buy_link VARCHAR(512),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_category (category),
  INDEX idx_color (color)
);
