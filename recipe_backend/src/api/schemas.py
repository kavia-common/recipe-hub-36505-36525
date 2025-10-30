from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field


# ----- User Schemas -----

class UserBase(BaseModel):
    email: EmailStr = Field(..., description="User email address")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Plaintext password for registration")


class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="Email for login")
    password: str = Field(..., description="Password for login")


class UserOut(UserBase):
    id: int = Field(..., description="User identifier")
    created_at: datetime = Field(..., description="Creation timestamp")

    class Config:
        from_attributes = True


# ----- Token Schemas -----

class Token(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type (bearer)")


# ----- Recipe Schemas -----

class RecipeBase(BaseModel):
    title: str = Field(..., description="Recipe title")
    description: Optional[str] = Field(None, description="Recipe description")
    image_url: Optional[str] = Field(None, description="Image URL")
    ingredients: Optional[str] = Field(None, description="JSON/text of ingredients")
    steps: Optional[str] = Field(None, description="JSON/text of steps")
    tags: Optional[str] = Field(None, description="Comma-separated or JSON tags")


class RecipeCreate(RecipeBase):
    pass


class RecipeUpdate(BaseModel):
    title: Optional[str] = Field(None, description="Updated title")
    description: Optional[str] = Field(None, description="Updated description")
    image_url: Optional[str] = Field(None, description="Updated image URL")
    ingredients: Optional[str] = Field(None, description="Updated ingredients")
    steps: Optional[str] = Field(None, description="Updated steps")
    tags: Optional[str] = Field(None, description="Updated tags")


class RecipeOut(RecipeBase):
    id: int = Field(..., description="Recipe identifier")
    owner_id: int = Field(..., description="Owner user id")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


# ----- Favorites Schemas -----

class FavoriteAction(BaseModel):
    recipe_id: int = Field(..., description="Recipe id to favorite or unfavorite")


class PaginatedRecipes(BaseModel):
    items: List[RecipeOut] = Field(..., description="Returned recipe items")
    total: int = Field(..., description="Total count across all pages")
    skip: int = Field(..., description="Records skipped")
    limit: int = Field(..., description="Page size")
