from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from src.api.security import get_password_hash, verify_password, create_access_token
from src.api.schemas import (
    UserCreate,
    UserLogin,
    UserOut,
    Token,
    RecipeCreate,
    RecipeUpdate,
    RecipeOut,
    PaginatedRecipes,
    FavoriteAction,
)
from src.api.deps import get_current_user
from src.db import crud
from src.db.models import User

router = APIRouter()


# -------- Auth Routes --------

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post(
    "/register",
    response_model=UserOut,
    summary="Register new user",
    description="Create a new user account with email and password.",
)
# PUBLIC_INTERFACE
def register_user(payload: UserCreate, db: Session = Depends(crud.SessionLocal)) -> UserOut:
    """
    Register a new user.

    Args:
        payload: UserCreate schema containing email and password.
        db: SQLAlchemy session.

    Returns:
        UserOut response with created user info.

    Raises:
        HTTPException 400 if email already exists.
    """
    existing = crud.get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = crud.User(email=payload.email, password_hash=get_password_hash(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@auth_router.post(
    "/login",
    response_model=Token,
    summary="Login",
    description="Authenticate with email and password to receive a JWT access token.",
)
# PUBLIC_INTERFACE
def login(payload: UserLogin, db: Session = Depends(crud.SessionLocal)) -> Token:
    """
    Authenticate user and issue JWT.

    Args:
        payload: UserLogin schema with email and password.
        db: SQLAlchemy session.

    Returns:
        Token schema with access_token and token_type.

    Raises:
        HTTPException 400 if invalid credentials.
    """
    user = crud.get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect email or password")
    token = create_access_token(subject=user.email)
    return Token(access_token=token, token_type="bearer")


# -------- User Routes --------

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.get(
    "/me",
    response_model=UserOut,
    summary="Get current user",
    description="Retrieve the profile of the authenticated user.",
)
# PUBLIC_INTERFACE
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    """
    Return the authenticated user's profile.
    """
    return current_user


# -------- Recipe Routes --------

recipes_router = APIRouter(prefix="/recipes", tags=["recipes"])


@recipes_router.get(
    "",
    response_model=PaginatedRecipes,
    summary="List recipes",
    description="List recipes with pagination, optional search by title/tags, and optional owner filter.",
)
# PUBLIC_INTERFACE
def list_recipes_endpoint(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    q: Optional[str] = Query(None, description="Search term for title/tags"),
    owner_id: Optional[int] = Query(None, description="Filter by owner user id"),
    db: Session = Depends(crud.SessionLocal),
) -> PaginatedRecipes:
    """
    Paginated recipe listing with optional search and owner filter.
    """
    items, total = crud.list_recipes(db, skip=skip, limit=limit, q=q, owner_id=owner_id)
    return PaginatedRecipes(items=items, total=total, skip=skip, limit=limit)


@recipes_router.post(
    "",
    response_model=RecipeOut,
    summary="Create recipe",
    description="Create a new recipe owned by the authenticated user.",
)
# PUBLIC_INTERFACE
def create_recipe_endpoint(
    payload: RecipeCreate,
    db: Session = Depends(crud.SessionLocal),
    current_user: User = Depends(get_current_user),
) -> RecipeOut:
    """
    Create a new recipe for the current user.
    """
    recipe = crud.create_recipe(
        db,
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        image_url=payload.image_url,
        ingredients=payload.ingredients,
        steps=payload.steps,
        tags=payload.tags,
    )
    return recipe


@recipes_router.get(
    "/{recipe_id}",
    response_model=RecipeOut,
    summary="Get recipe",
    description="Fetch a single recipe by ID.",
)
# PUBLIC_INTERFACE
def get_recipe_endpoint(recipe_id: int, db: Session = Depends(crud.SessionLocal)) -> RecipeOut:
    """
    Retrieve a single recipe by id.
    """
    recipe = crud.get_recipe(db, recipe_id)
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return recipe


@recipes_router.put(
    "/{recipe_id}",
    response_model=RecipeOut,
    summary="Update recipe",
    description="Update fields of an existing recipe. Only the owner can update.",
)
# PUBLIC_INTERFACE
def update_recipe_endpoint(
    recipe_id: int,
    payload: RecipeUpdate,
    db: Session = Depends(crud.SessionLocal),
    current_user: User = Depends(get_current_user),
) -> RecipeOut:
    """
    Update a recipe if owned by the current user.
    """
    recipe = crud.update_recipe(
        db,
        recipe_id=recipe_id,
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        image_url=payload.image_url,
        ingredients=payload.ingredients,
        steps=payload.steps,
        tags=payload.tags,
    )
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found or not owned by user")
    return recipe


@recipes_router.delete(
    "/{recipe_id}",
    status_code=204,
    summary="Delete recipe",
    description="Delete a recipe if owned by the authenticated user.",
)
# PUBLIC_INTERFACE
def delete_recipe_endpoint(
    recipe_id: int,
    db: Session = Depends(crud.SessionLocal),
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Delete a recipe owned by the current user.
    """
    ok = crud.delete_recipe(db, recipe_id=recipe_id, owner_id=current_user.id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found or not owned by user")
    return None


# -------- Favorites Routes --------

favorites_router = APIRouter(prefix="/favorites", tags=["favorites"])


@favorites_router.post(
    "",
    status_code=201,
    summary="Add favorite",
    description="Add a recipe to the authenticated user's favorites.",
)
# PUBLIC_INTERFACE
def add_favorite_endpoint(
    payload: FavoriteAction,
    db: Session = Depends(crud.SessionLocal),
    current_user: User = Depends(get_current_user),
):
    """
    Add a recipe to the current user's favorites.
    """
    fav = crud.add_favorite(db, user_id=current_user.id, recipe_id=payload.recipe_id)
    if fav is None:
        # idempotent
        return {"message": "Already favorited or failed"}
    return {"message": "Favorited"}


@favorites_router.delete(
    "",
    status_code=204,
    summary="Remove favorite",
    description="Remove a recipe from the authenticated user's favorites.",
)
# PUBLIC_INTERFACE
def remove_favorite_endpoint(
    payload: FavoriteAction,
    db: Session = Depends(crud.SessionLocal),
    current_user: User = Depends(get_current_user),
):
    """
    Remove a recipe from the current user's favorites.
    """
    crud.remove_favorite(db, user_id=current_user.id, recipe_id=payload.recipe_id)
    return None


@favorites_router.get(
    "",
    response_model=List[RecipeOut],
    summary="List my favorites",
    description="List the authenticated user's favorite recipes.",
)
# PUBLIC_INTERFACE
def list_my_favorites_endpoint(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(crud.SessionLocal),
    current_user: User = Depends(get_current_user),
) -> List[RecipeOut]:
    """
    List favorite recipes for the current user.
    """
    return crud.list_favorites_by_user(db, user_id=current_user.id, skip=skip, limit=limit)
