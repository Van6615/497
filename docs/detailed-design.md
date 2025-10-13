# AI Outfit Advisor — Detailed System Design (Submission)

**Filename**: `detailed_system_design.md`  
**Tech Stack**: Frontend **Vue.js (JavaScript)** · Backend **Python + FastAPI** · DB **MySQL (SQL)** · Data **JSON** · External **LLM API, Weather API**

---

## 1. Customer Overview
*(Team-approved version)*

### Who is the customer?
Everyday users (students/office workers) who need quick, weather- and occasion-aware outfit decisions.

### Pain points
- Little time/skill to match outfits.
- Current outfits often mismatch weather/occasion.
- Want one-click, complete looks with items they can actually buy.

### Must-have features
- **Profile & preferences**: style tags; cold/hot sensitivity; optional basic body data; photo optional for privacy.
- **Weather & occasion**: input city; choose occasion (class/commute/sports/interview, etc.); system fetches real-time weather.
- **One-click recommendation**: structured outfit (TOP/BOTTOM/OUTERWEAR/SHOES/ACCESSORIES) + reasoning + suitable temperature range.
- **Shoppable items**: each piece shows image and a buy link.
- **UI/UX**: card-style display; “Try another” and “Save”.
- **Privacy**: only store necessary anonymous traits.

### Nice-to-have
- Aesthetic scoring (rules + AI check).
- Size suggestion (reference only).
- Upload reference images for style.
- Multiple options.

---

## 2. Use Cases & Requirements
**UC-01 Sign up / Login** — Create account and authenticate.

**UC-02 Maintain Profile** — Save/update body type, skin tone, style tags, thermo preference (cold/hot/normal). Optional photo.

**UC-03 Generate Outfit** — Input occasion and city (or direct weather); system returns a structured outfit and purchase links.

**UC-04 Display & Save** — Card-style UI presents the outfit; user can save/favorite; request a new variation.

**UC-05 Feedback (optional)** — User rates results for later improvement.

**Non-functional**
- **Performance**: P95 API latency < 1200 ms (excluding LLM latency).
- **Availability**: 99% for core endpoints.
- **Privacy/Security**: least-privilege data; optional deletion of original photos after analysis; hashed passwords.

---

## 3. Architecture
```
[ Vue Frontend ] ⇄ JSON ⇄ [ FastAPI Backend ] ⇄ [ MySQL ]
                                 │
                                 ├─ LLM API (text/multimodal)
                                 └─ Weather API (real-time)
```
**Flow**: Frontend collects inputs → Backend enriches context (weather), calls LLM to generate a structured outfit → Backend maps abstract pieces to concrete items in MySQL → returns structured JSON to frontend.

---

## 4. Technology Choices
- **Frontend**: Vue 3 + a UI library (Ant Design Vue / Element Plus)
- **Backend**: Python 3.11, FastAPI, Uvicorn, Pydantic
- **Database**: MySQL 8; SQLAlchemy (or raw SQL)
- **External**:
  - LLM: OpenAI / Claude / Gemini (choose one by availability)
  - Weather: OpenWeatherMap or HeWeather
- **Data**: JSON; **Auth**: JWT access tokens

---

## 5. Data Model (ER & Tables)
### 5.1 ER overview
- `users (1) — (1) profiles`
- `users (1) — (n) outfits`
- `outfits (n) — (m) items` via `outfit_items`

### 5.2 SQL DDL (or ORM equivalent)
```sql
-- users
CREATE TABLE users (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(64) UNIQUE NOT NULL,
  password_hash VARCHAR(128) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- profiles (user profile)
CREATE TABLE profiles (
  user_id BIGINT PRIMARY KEY,
  body_type VARCHAR(32),            -- e.g., pear, inverted_triangle, hourglass
  skin_tone VARCHAR(32),
  style_tags JSON,                  -- array of strings
  thermo_pref ENUM('cold','hot','normal') DEFAULT 'normal',
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- items (catalog)
CREATE TABLE items (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  category ENUM('TOP','BOTTOM','OUTER','SHOES','ACCESSORY') NOT NULL,
  name VARCHAR(120) NOT NULL,
  color VARCHAR(32),
  material VARCHAR(64),
  style_tags JSON,
  season VARCHAR(64),               -- suitable season/temp
  image_url VARCHAR(255),
  buy_link VARCHAR(255)
);
CREATE INDEX idx_items_cat_color ON items(category, color);

-- outfits (generated results)
CREATE TABLE outfits (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  summary JSON NOT NULL,            -- TOP/BOTTOM/OUTER/SHOES/ACCESSORIES/reason/temp_range
  score DECIMAL(4,2),               -- aesthetic score (optional)
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- outfit_items (mapping)
CREATE TABLE outfit_items (
  outfit_id BIGINT NOT NULL,
  item_id BIGINT NOT NULL,
  role ENUM('TOP','BOTTOM','OUTER','SHOES','ACCESSORY') NOT NULL,
  PRIMARY KEY(outfit_id, item_id, role),
  FOREIGN KEY (outfit_id) REFERENCES outfits(id),
  FOREIGN KEY (item_id) REFERENCES items(id)
);
```

---

## 6. API Design (FastAPI)
_All responses are JSON. Unauthorized → `401`; validation errors → `422`._

### 6.1 Auth
- `POST /api/auth/login`
  - **req** `{ "username": "alice", "password": "***" }`
  - **res** `{ "token": "<jwt>" }`

### 6.2 Profile
- `GET /api/profile` → current user profile
- `PUT /api/profile`
  - **req** `{ body_type?, skin_tone?, style_tags?: string[], thermo_pref?: 'cold'|'hot'|'normal' }`
  - **res** `{ ok: true }`

### 6.3 Items
- `GET /api/items/search?category=OUTER&color=beige&style=minimal`
  - **res** `[{ id, name, image_url, buy_link, color, material, style_tags, season }]`

### 6.4 Recommend (core)
- `POST /api/recommend`
  - **req**
  ```json
  {
    "occasion": "commute" | "business" | "date" | "sport" | "interview",
    "city": "Chicago",
    "weather": { "temp": 6, "desc": "windy, drizzle" },
    "use_profile": true
  }
  ```
  - **res (example)**
  ```json
  {
    "outfit": {
      "TOP": "Off‑white turtleneck sweater",
      "BOTTOM": "Brown corduroy wide‑leg pants",
      "OUTER": "Khaki wool overcoat",
      "SHOES": "Brown lace‑up boots",
      "ACCESSORIES": ["Brown leather belt", "Beige scarf"],
      "reason": "Earth tones, commute‑ready, layered for 5–12°C",
      "temp_range": "5–12°C"
    },
    "items": {
      "TOP": {"id":101,"name":"Off‑white turtleneck","buy_link":"...","image_url":"..."},
      "BOTTOM": {"id":202, "name":"Brown corduroy pants", "buy_link":"...", "image_url":"..."},
      "OUTER": {"id":303, "name":"Khaki overcoat", "buy_link":"...", "image_url":"..."},
      "SHOES": {"id":404, "name":"Brown boots", "buy_link":"...", "image_url":"..."},
      "ACCESSORIES": [{"id":505, "name":"Leather belt"}, {"id":506, "name":"Beige scarf"}]
    },
    "score": 8.3
  }
  ```

**Error codes**
- `429`: LLM throttling/quota
- `502`: Upstream failure (LLM/Weather)
- `503`: Internal circuit‑breaker/temporary degrade
- `200 + { "partial": true }`: partial match (one or more conceptual items)

---

## 7. Recommendation Engine
### 7.1 Inputs
- **Profile**: body type, skin tone, style tags, thermo preference
- **Context**: occasion, temperature/weather (from city/Weather API or direct)
- **Catalog**: `items` table for grounding

### 7.2 Pipeline
1. **Environment**: fetch weather by city if needed; compute effective temperature `T_eff`: +5°C if cold‑sensitive, −3°C if heat‑sensitive.
2. **Pre‑filter**: select candidate items by category/season/color to reduce hallucination and ease matching.
3. **LLM generation**: prompt for strict structured JSON (TOP/BOTTOM/OUTER/SHOES/ACCESSORIES/reason/temp_range) with constraints (≤3 colors, layering rules).
4. **Grounding**: match each conceptual piece to `items` using attribute/keyword search; if none, mark **conceptual** and find similar alternatives.
5. **Aesthetic scoring**: rules (color harmony, style coherence, body‑friendly checks) and/or LLM scoring with terse explanation.
6. **Completeness check**: if critical category missing or score below threshold, **retry once** with adjusted prompt/filters.

### 7.3 Prompt (server‑side template)
```
You are a professional stylist. Generate ONE outfit as JSON with keys:
TOP, BOTTOM, OUTER (nullable), SHOES, ACCESSORIES (array), reason, temp_range.
Constraints:
- occasion: {occasion}
- effective temperature: {Teff}°C; weather: {weather_desc}
- style tags: {style_tags}; body type: {body_type}; skin tone: {skin_tone}
- ≤3 colors total; if Teff<10 include warm outerwear or thermal layer.
Return ONLY valid JSON.
```

### 7.4 Degrade strategies
- **LLM unavailable**: rule‑based templates per temperature band & occasion.
- **No catalog match**: allow 1–2 conceptual items with a visible label and suggest similars; log gaps to enrich catalog.
- **Weather unavailable**: use user‑provided weather or seasonal defaults by city.

---

## 8. Aesthetic Engine (Quality Gate)
- **Rule checks**
  - Color harmony: ≤3 dominant colors; avoid large clashing pairs.
  - Style coherence: business looks must avoid athletic pieces like tank tops/flip‑flops.
  - Body‑friendly patterns:
    - Inverted triangle: add visual weight below (A‑line/wide‑leg), avoid exaggerated shoulder pads.
    - Pear: light‑top/dark‑bottom; avoid tight light‑colored pants.
- **LLM scoring (optional)**: `score ∈ [1,10]` + 1–2 lines of rationale for sorting/filtering.

---

## 9. Frontend UX
- **Pages**: Login / Profile / Recommend / Results
- **Cards**: image + piece list + reasoning + temp range + buy buttons
- **States**: conceptual items labeled with a gray tag
- **Actions**: Save/Favorite, "Try another", Copy outfit list

---

## 10. Security & Privacy
- JWT auth; store password with bcrypt/argon2.
- Optional deletion of original photos post‑analysis.
- Minimal data sent to external services (anonymous traits only).

---

## 11. Testing
- **Unit**: profile validation, item search, degrade rules
- **Integration**: `/api/recommend` with `5°C + drizzle` must include outerwear or warm layering
- **E2E**: form → backend → DB → structured result
- **Acceptance**: 20 random runs, conceptual‑item ratio ≤ 30%

---

## 12. Milestones
- **M1 (Week 1)**: DB schema + `/profile`, `/items`, `/recommend` stubs; `/recommend` returns static example
- **M2 (Week 2)**: integrate Weather API + real LLM; implement catalog grounding
- **M3 (Week 3)**: add aesthetic scoring + degrade paths; finalize Vue cards; prepare Q&A

---

## 13. Backend Skeleton (illustrative)
```python
# app.py
from fastapi import FastAPI, Depends
from pydantic import BaseModel

app = FastAPI()

class RecommendReq(BaseModel):
    occasion: str
    city: str | None = None
    weather: dict | None = None
    use_profile: bool = True

@app.post("/api/recommend")
async def recommend(req: RecommendReq, user=Depends(...)):
    # 1) Build context (weather → Teff)
    # 2) Pre-filter + LLM generation
    # 3) Catalog grounding + aesthetic scoring
    return {"outfit": {...}, "items": {...}, "score": 8.1}
```
