# Detailed Design Document

本文件包含系统详细设计的所有核心部分：项目概览、模块拆分、以及三张 GitHub 可渲染的 Mermaid 图（流程图、时序图、架构图）。

---

## 1. Project Overview
The **AI Smart Styling Advisor** provides personalized outfit recommendations by combining:
- User profile (body data, style preferences)
- Context (occasion/scene) and **real-time weather**
- AI reasoning (LLM) and a curated **item database**
- A simple **web frontend** that shows outfit cards with purchase/view links

目标：给出**可穿、好看、可购买**的搭配建议，并支持多平台扩展（Web → 小程序/APP）。

---

## 2. Module Breakdown
### 2.1 User Profile Module
- 输入方式：**照片（可选）**与**手动数据**（身高/体重/三围、风格标签）
- 隐私：图片仅用于分析即可删除，存储匿名化特征与标签
- 风格：支持自由描述→标签映射（LLM 解析）与多选标签

### 2.2 Recommendation Engine
- 获取**城市/场景/风格** → 调用 **天气 API**
- 将**用户画像 + 天气/场景**喂给 **LLM** 生成结构化搭配文本
- 将文本中的品类/颜色/材质等关键词**匹配本地商品库**（必要时回退相似项）

### 2.3 Aesthetic Evaluation
- 规则过滤（色彩数量、风格一致性、季节/温感）+ LLM 打分（可选）

### 2.4 Display & E-commerce
- 前端卡片化展示：单品缩略图、文字描述、适配温度、**购买/查看**链接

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
```
---

## 3b. Sequence Diagram (GitHub-safe)
```mermaid
sequenceDiagram
  participant U as User
  participant FE as Frontend (React/Vue)
  participant API as Backend (FastAPI)
  participant W as Weather API
  participant LLM as AI Model (LLM)
  participant DB as Item Database

  U->>FE: Input city, scene, style
  FE->>API: POST /api/recommend (JSON)
  API->>W: Fetch current weather
  W-->>API: Temp & condition
  API->>LLM: Profile + weather context
  LLM-->>API: Structured outfit (TOP/BOTTOM/OUTER/SHOES/ACC)
  API->>DB: Match items by attributes/keywords
  DB-->>API: Matched product list
  API-->>FE: Outfit JSON (items + notes + temp range)
  FE-->>U: Render cards & links                                                                                   flowchart TD
  FE[Frontend (React/Vue)] -->|HTTP| API[Backend (FastAPI)]
  API -->|Call| W[Weather API]
  API -->|Prompt/Parse| LLM[AI Model (LLM)]
  API --> DB[(Item Database)]
  W --> API
  LLM --> API
  DB --> API
  API --> FE
