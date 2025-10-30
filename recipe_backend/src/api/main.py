from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.db.session import init_db

app = FastAPI(
    title="Recipe Hub Backend",
    description="Backend API for a fullstack recipe application. Provides endpoints for recipes, users, and favorites.",
    version="0.1.0",
    openapi_tags=[
        {"name": "health", "description": "Service health and diagnostics"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    """Initialize database tables on application startup."""
    init_db()


@app.get("/", tags=["health"], summary="Health Check", description="Simple health check endpoint returning a status message.")
def health_check():
    """
    Health check endpoint.

    Returns:
        JSON object containing a simple status message.
    """
    return {"message": "Healthy"}
