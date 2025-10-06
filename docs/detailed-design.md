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
## 3b. Sequence Diagram (GitHub-safe)
```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend (React/Vue)
    participant API as Backend (FastAPI)
    participant W as Weather API
    participant LLM as AI Model (LLM)
    participant DB as Item Database

    U->>FE: Input city, scene, and style
    FE->>API: Send request (JSON payload)
    API->>W: Fetch current weather data
    W-->>API: Return temperature & condition
    API->>LLM: Send user profile + weather info
    LLM-->>API: Return outfit recommendation text
    API->>DB: Query matching items by keywords
    DB-->>API: Return matched product list
    API-->>FE: Return formatted outfit solution
    FE-->>U: Display results and purchase links
