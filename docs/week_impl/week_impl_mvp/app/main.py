from fastapi import FastAPI
from app.routers.api_items import router as items_router

app = FastAPI(title="Outfit Product & Matching API", version="0.1.0")

@app.get("/")
def root():
    return {"message": "ok"}

app.include_router(items_router)
