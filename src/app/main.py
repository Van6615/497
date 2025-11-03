# src/app/main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 现有的 items 路由
from app.routers.api_items import router as items_router

# 新增：你的指挥路由
from app.routers.api_command import router as command_router

app = FastAPI(title="Outfit Advisor API", version="0.1.0")

# CORS（前端本地/小程序联调需要）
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

# 保持已有路由
app.include_router(items_router)

# 新增：挂载你的路由
app.include_router(command_router)
