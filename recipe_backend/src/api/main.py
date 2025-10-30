import os
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.db.session import init_db
from src.api.routers import auth_router, users_router, recipes_router, favorites_router

openapi_tags = [
    {"name": "health", "description": "Service health and diagnostics"},
    {"name": "auth", "description": "Authentication (register/login)"},
    {"name": "users", "description": "User profile and management"},
    {"name": "recipes", "description": "Recipe browsing and management"},
    {"name": "favorites", "description": "User favorite recipes"},
]

app = FastAPI(
    title="Recipe Hub Backend",
    description="Backend API for a fullstack recipe application. Provides endpoints for recipes, users, and favorites.",
    version="0.1.0",
    openapi_tags=openapi_tags,
)

# CORS origins from env (comma-separated); fallback to 'http://localhost:3000' per requirements.
# Ensure Authorization and Content-Type headers are allowed for bearer auth and JSON.
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000")
origins: List[str] = [o.strip() for o in cors_origins.split(",")] if cors_origins else ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.on_event("startup")
def on_startup() -> None:
    """Initialize database tables on application startup."""
    init_db()


from pydantic import BaseModel, Field

class HealthStatus(BaseModel):
    status: str = Field(..., description="Service status string")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="API version")

@app.get(
    "/",
    tags=["health"],
    summary="Health Check",
    description="Simple health check endpoint returning a status message.",
    response_model=HealthStatus,
)
def health_check() -> HealthStatus:
    """
    Health check endpoint.

    Returns:
        HealthStatus: Simple service status payload.
    """
    return HealthStatus(status="ok", service="recipe-backend", version="0.1.0")


# Include API routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(recipes_router)
app.include_router(favorites_router)
