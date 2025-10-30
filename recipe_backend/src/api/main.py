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

# CORS origins from env (comma-separated); fallback to '*'
cors_origins = os.getenv("CORS_ORIGINS", "*")
origins: List[str] = [o.strip() for o in cors_origins.split(",")] if cors_origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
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


# Include API routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(recipes_router)
app.include_router(favorites_router)
