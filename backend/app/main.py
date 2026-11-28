from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import router

# Docs are served under /api so they are reachable through the same Vercel rewrite
# (/api/* -> Python function) as the API itself.
app = FastAPI(
    title="DecisionOps API",
    version="0.1.0",
    description="Self-hosted AI decision-support platform",
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix="/api/v1")

@app.get("/")
@app.get("/api")
def root(): return {"name": "DecisionOps", "docs": "/api/docs", "api": "/api/v1"}
