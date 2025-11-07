# app/main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.api_items import router as items_router
from app.routers.api_command import router as command_router

app = FastAPI(title="Outfit Advisor API", version="0.1.0")

# CORS: allow frontend and local dev access
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS", "*").split(","),  # For demo stage, simply "*"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def ping():
    return {"ok": True}

# Item catalog endpoints (Team A)
app.include_router(items_router)

# Command endpoints (Harry’s /api/command)
app.include_router(command_router)
