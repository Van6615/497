# src/app/main.py

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

# 引入队友的 DB 和 路由
from app.db import engine
from app.routers.api_items import router as items_router
from app.routers.api_command import router as command_router

# 🔥 引入你的 User Profile 路由 (路径没变)
from app.routers.user_profile import router as user_profile_router
from app.routers.user_profile import compat_router as user_profile_compat_router

# 🔥 引入你的模型 (改名后)
from app.model_user import UserProfile

# 生命周期：启动时自动建表
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 这会在队友的 outfit.db 里创建 userprofile 表
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(title="Outfit Advisor API", version="0.1.0", lifespan=lifespan)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def ping():
    return {"ok": True}

# 注册路由
app.include_router(items_router)
app.include_router(command_router)
app.include_router(user_profile_router)
app.include_router(user_profile_compat_router)