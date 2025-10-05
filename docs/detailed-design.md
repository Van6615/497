```mermaid
flowchart LR
  U[用户输入\n(城市/场景/偏好)] --> V[变量校验与存储\n(Session/Profile)]
  V --> T[生成标签与指令\nOccasion + Style Tags]
  T --> R[后端路由控制器]
  R -->|天气数据| W[Weather API]
  R -->|造型决策| LLM[LLM 模型调用]
  R -->|商品匹配| DB[(商品数据库)]
  W --> LLM
  LLM --> Match[生成 Outfit 描述 → 匹配商品]
  DB --> Match
  Match --> FE[前端显示推荐卡片]
```
```mermaid
sequenceDiagram
  participant U as User
  participant FE as Frontend
  participant BE as Backend(FastAPI)
  participant W as WeatherAPI
  participant L as LLM
  participant D as DB

  U->>FE: 输入城市/场景/风格
  FE->>BE: POST /api/recommend
  BE->>W: 获取天气信息
  BE->>L: 调用 LLM 生成穿搭方案
  L-->>BE: 返回结构化 Outfit
  BE->>D: 匹配商品信息
  BE-->>FE: 返回 Outfit JSON
  FE-->>U: 展示推荐卡片
```


---

## 1. System Flowchart (GitHub-safe)
```mermaid
flowchart LR
  U[User Input (City Scene Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R -->|Weather Data| W[Weather API]
  R -->|Styling Logic| LLM[AI Model (LLM)]
  R -->|Product Matching| DB[(Item Database)]
  W --> LLM
  LLM --> Match[Outfit Generation and Matching]
  DB --> Match
  Match --> FE[Frontend Display Cards]
cat >> docs/detailed-design.md << "EOF"

---

## 1. System Flowchart (GitHub-safe)
```mermaid
flowchart LR
  U[User Input (City Scene Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R -->|Weather Data| W[Weather API]
  R -->|Styling Logic| LLM[AI Model (LLM)]
  R -->|Product Matching| DB[(Item Database)]
  W --> LLM
  LLM --> Match[Outfit Generation and Matching]
  DB --> Match
  Match --> FE[Frontend Display Cards]

---

## 1. System Flowchart (GitHub-safe)
\`\`\`mermaid
flowchart LR
  U[User Input (City Scene Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R -->|Weather Data| W[Weather API]
  R -->|Styling Logic| LLM[AI Model (LLM)]
  R -->|Product Matching| DB[(Item Database)]
  W --> LLM
  LLM --> Match[Outfit Generation and Matching]
  DB --> Match
  Match --> FE[Frontend Display Cards]
\`\`\`
