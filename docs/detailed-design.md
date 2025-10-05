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
