# AI Smart Styling Advisor System: Detailed Design Document

## 1. Overview
This document provides a detailed design of the AI Smart Styling Advisor System. It includes the architecture overview, functional modules, and key implementation flow.

---

## 2. System Architecture
The system consists of four main modules:
1. **User Profile Module** – collects user data (photo, style preferences, body type, etc.)
2. **Intelligent Recommendation Engine** – combines user profile, weather, and product data to produce outfit suggestions.
3. **Aesthetic Evaluation Module** – evaluates outfit combinations for visual harmony and consistency.
4. **Display & E-commerce Module** – displays the recommended outfits and provides purchase links.

---

## 3. System Flowchart
```mermaid
flowchart LR
    U[User Input (City, Scene, Style)] --> V[Validate & Store Profile]
    V --> T[Generate Tags & Commands]
    T --> R[Backend Router]
    R --> W[Weather API]
    R --> LLM[AI Model (GPT / Gemini)]
    R --> DB[(Product Database)]
    LLM --> Match[Outfit Generation & Matching]
    DB --> Match
    Match --> FE[Frontend Display (Cards & Purchase Links)]
