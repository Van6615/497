# Detailed Design Document

---

## 1. Project Overview
The AI Smart Styling Advisor System aims to provide users with personalized outfit recommendations based on body data, preferences, occasion, and weather.  
It integrates multiple AI and data components, including:
- **Frontend (React/Vue)** for user interaction  
- **Backend (FastAPI)** for processing logic  
- **AI Model (LLM)** for style reasoning  
- **Weather API** for environmental adaptation  
- **Product Database** for matchable items

---

## 2. Module Breakdown
### 2.1 User Profile Module
Handles data input, photo upload, and style preference selection.  
Supports:
- Full-body image analysis (optional)
- Manual body data input (height, weight, measurements)
- Style tag selection (e.g., minimalist, vintage)
- Privacy control (data deletion after processing)

### 2.2 Recommendation Engine
Combines user profile + weather + occasion to generate AI-driven outfit plans.  
Key steps:
1. Get user input (style, city, scene)
2. Call weather API for live data
3. Generate structured outfit plan via LLM
4. Match with product database for real purchasable items

### 2.3 Aesthetic Evaluation Module
Evaluates outfit coordination and color harmony using rules + AI scoring.

### 2.4 Display & E-Commerce Module
Frontend renders results, product images, and purchase links.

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
