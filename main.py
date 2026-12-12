from fastapi import FastAPI

from app.api.post import router as posts_router

app = FastAPI(title="Blog API")

app.include_router(posts_router)

@app.get("/health")
def health():
    return {"status": "ok"}
