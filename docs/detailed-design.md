## 3. System Flowchart

```mermaid
flowchart LR
    U[User Input (City, Scene, Style)] --> V[Validate and Store (Session/Profile)]
    V --> T[Generate Tags and Commands]
    T --> R[Backend Router]
    R --> W[Weather API]
    R --> LLM[AI Model (LLM)]
    R --> DB[Item Database]
    W --> LLM
    LLM --> M[Outfit Generation and Matching]
    DB --> M
    M --> FE[Frontend Display Cards]

---

## 3a. System Flowchart (GitHub-safe)
```mermaid
flowchart LR
  U[User Input (City, Scene, Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R --> W[Weather API]
  R --> LLM[AI Model (LLM)]
  R --> DB[Item Database]
  W --> LLM
  LLM --> M[Outfit Generation and Matching]
  DB --> M
  M --> FE[Frontend Display Cards]

---

## 3a. System Flowchart (GitHub-safe)
```mermaid
flowchart LR
  U[User Input (City, Scene, Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R --> W[Weather API]
  R --> LLM[AI Model (LLM)]
  R --> DB[Item Database]
  W --> LLM
  LLM --> M[Outfit Generation and Matching]
  DB --> M
  M --> FE[Frontend Display Cards]

完成后刷新 GitHub 页面，你会同时看到：
- 原来的 “3. System Flowchart”（旧的，可能渲染失败）
- 新增的 “3a. System Flowchart (GitHub-safe)”（能正常显示）

---

## 可选：如果你想把旧的渲染失败那段删掉

确认新图显示正常后，再执行这段把**旧的 3. System Flowchart 区块**删掉（只删旧块，不影响其他内容；已做过备份）：

```bash
# 用 sed 删除从“## 3. System Flowchart”到下一个``` 代码块结束之间的内容
sed -i '/^## 3\. System Flowchart/,/^```$/d' docs/detailed-design.md

git add docs/detailed-design.md
git commit -m "docs: remove old broken flowchart block"
git push origin main



## 3c. Architecture Diagram (GitHub-safe)
```mermaid
flowchart TD
  FE[Frontend (React/Vue)] -->|HTTP| API[Backend (FastAPI)]
  API -->|Call| W[Weather API]
  API -->|Prompt/Parse| LLM[AI Model (LLM)]
  API --> DB[(Item Database)]
  W --> API
  LLM --> API
  DB --> API
  API --> FE
[200~git add docs/detailed-design.md
git commit -m "docs: add 3c Architecture Diagram (GitHub-safe) to detailed design"
git push origin main~

---

## 3a. System Flowchart (GitHub-safe)
```mermaid
flowchart LR
  U[User Input (City, Scene, Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R --> W[Weather API]
  R --> LLM[AI Model (LLM)]
  R --> DB[Item Database]
  W --> LLM
  LLM --> M[Outfit Generation and Matching]
  DB --> M
  M --> FE[Frontend Display Cards]
---

## 3a. System Flowchart (GitHub-safe)
```mermaid
flowchart LR
  U[User Input (City, Scene, Style)] --> V[Validate and Store (Session/Profile)]
  V --> T[Generate Tags and Commands]
  T --> R[Backend Router]
  R --> W[Weather API]
  R --> LLM[AI Model (LLM)]
  R --> DB[Item Database]
  W --> LLM
  LLM --> M[Outfit Generation and Matching]
  DB --> M
  M --> FE[Frontend Display Cards]
sequenceDiagram
  participant U as User
  participant FE as Frontend
  participant BE as Backend (FastAPI)
  participant W as Weather API
  participant L as LLM
  participant D as Item DB

  U->>FE: Fill city/occasion/style
  FE->>BE: POST /api/recommend (JSON)
  BE->>W: Fetch weather
  BE->>L: Prompt with profile + weather
  L-->>BE: Structured outfit (TOP/BOTTOM/...)
  BE->>D: Match items by attributes
  BE-->>FE: Outfit JSON
  FE-->>U: Render cards with links
flowchart TD
  FE[Frontend (React/Vue)] -->|HTTP| API[Backend (FastAPI)]
  API -->|Call| W[Weather API]
  API -->|Prompt/Parse| LLM[AI Model (LLM)]
  API --> DB[(Item Database)]
  W --> API
  LLM --> API
  DB --> API
  API --> FE
