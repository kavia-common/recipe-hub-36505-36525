from typing import List, Optional, Tuple

from sqlalchemy import func, select, or_, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.db.models import User, Recipe, Favorite


# Internal placeholder for password hashing to be implemented in auth step
def _hash_password(plain_password: str) -> str:
    """
    Placeholder hashing function.
    In a future step, replace with passlib context (bcrypt) and verify functions.
    """
    # DO NOT use in production; this is just to allow DB creation flows for now.
    return f"hashed::{plain_password}"


# -----------------------
# Users
# -----------------------

# PUBLIC_INTERFACE
def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """
    Retrieve a user by email.

    Args:
        db: Active SQLAlchemy session.
        email: Email address to search.

    Returns:
        User if found, otherwise None.
    """
    return db.scalar(select(User).where(User.email == email))


# PUBLIC_INTERFACE
def create_user(db: Session, email: str, password: str) -> User:
    """
    Create a new user with a hashed password (placeholder).

    Args:
        db: Active SQLAlchemy session.
        email: New user's email (must be unique).
        password: Plain text password to be hashed (placeholder currently).

    Returns:
        The created User instance.

    Raises:
        IntegrityError: If email is not unique.
    """
    user = User(email=email, password_hash=_hash_password(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(user)
    return user


# -----------------------
# Recipes
# -----------------------

# PUBLIC_INTERFACE
def list_recipes(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    q: Optional[str] = None,
    owner_id: Optional[int] = None,
) -> Tuple[List[Recipe], int]:
    """
    List recipes with pagination, optional search, and optional owner filter.

    Args:
        db: Active SQLAlchemy session.
        skip: Number of records to skip.
        limit: Max number of records to return.
        q: Optional search term to match title or tags.
        owner_id: Optional owner filter.

    Returns:
        A tuple of (recipes list, total count).
    """
    stmt = select(Recipe)
    count_stmt = select(func.count(Recipe.id))

    conditions = []
    if q:
        like = f"%{q.lower()}%"
        # Use case-insensitive LIKE compatible across backends by lowering both sides
        conditions.append(
            or_(
                func.lower(Recipe.title).like(like),
                func.lower(Recipe.tags).like(like),
            )
        )
    if owner_id is not None:
        conditions.append(Recipe.owner_id == owner_id)

    if conditions:
        from sqlalchemy import and as sql_and

        stmt = stmt.where(sql_and(*conditions))
        count_stmt = count_stmt.where(sql_and(*conditions))

    total = db.scalar(count_stmt) or 0
    results = db.execute(stmt.order_by(Recipe.created_at.desc()).offset(skip).limit(limit)).scalars().all()
    return results, int(total)


# PUBLIC_INTERFACE
def get_recipe(db: Session, recipe_id: int) -> Optional[Recipe]:
    """
    Get a single recipe by ID.

    Args:
        db: Active SQLAlchemy session.
        recipe_id: ID of the recipe.

    Returns:
        Recipe or None if not found.
    """
    return db.get(Recipe, recipe_id)


# PUBLIC_INTERFACE
def create_recipe(
    db: Session,
    *,
    owner_id: int,
    title: str,
    description: Optional[str] = None,
    image_url: Optional[str] = None,
    ingredients: Optional[str] = None,
    steps: Optional[str] = None,
    tags: Optional[str] = None,
) -> Recipe:
    """
    Create a new recipe.

    Args:
        db: Active SQLAlchemy session.
        owner_id: ID of the recipe owner (User).
        title: Recipe title.
        description: Optional description.
        image_url: Optional image URL.
        ingredients: Optional JSON/text of ingredients.
        steps: Optional JSON/text of steps.
        tags: Optional comma-separated tags or JSON.

    Returns:
        The created Recipe instance.
    """
    recipe = Recipe(
        owner_id=owner_id,
        title=title,
        description=description,
        image_url=image_url,
        ingredients=ingredients,
        steps=steps,
        tags=tags,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


# PUBLIC_INTERFACE
def update_recipe(
    db: Session,
    *,
    recipe_id: int,
    owner_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    image_url: Optional[str] = None,
    ingredients: Optional[str] = None,
    steps: Optional[str] = None,
    tags: Optional[str] = None,
) -> Optional[Recipe]:
    """
    Update a recipe if the owner matches.

    Args:
        db: Active SQLAlchemy session.
        recipe_id: ID of the recipe to update.
        owner_id: ID of the owner attempting the update.
        title, description, image_url, ingredients, steps, tags: Optional updated fields.

    Returns:
        Updated Recipe or None if not found or not owned by user.
    """
    recipe = db.get(Recipe, recipe_id)
    if not recipe or recipe.owner_id != owner_id:
        return None

    if title is not None:
        recipe.title = title
    if description is not None:
        recipe.description = description
    if image_url is not None:
        recipe.image_url = image_url
    if ingredients is not None:
        recipe.ingredients = ingredients
    if steps is not None:
        recipe.steps = steps
    if tags is not None:
        recipe.tags = tags

    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


# PUBLIC_INTERFACE
def delete_recipe(db: Session, *, recipe_id: int, owner_id: int) -> bool:
    """
    Delete a recipe if the owner matches.

    Args:
        db: Active SQLAlchemy session.
        recipe_id: ID of the recipe to delete.
        owner_id: Expected owner ID; must match.

    Returns:
        True if deleted, False if not found or not owned by user.
    """
    recipe = db.get(Recipe, recipe_id)
    if not recipe or recipe.owner_id != owner_id:
        return False

    db.delete(recipe)
    db.commit()
    return True


# -----------------------
# Favorites
# -----------------------

# PUBLIC_INTERFACE
def add_favorite(db: Session, *, user_id: int, recipe_id: int) -> Optional[Favorite]:
    """
    Add a recipe to user's favorites.

    Args:
        db: Active SQLAlchemy session.
        user_id: ID of the user.
        recipe_id: ID of the recipe.

    Returns:
        Favorite if added, or None if already exists.
    """
    # Check if already exists using explicit select for the composite PK
    query = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.recipe_id == recipe_id,
    )
    existing: Optional[Favorite] = db.scalar(query)
    if existing is not None:
        return None

    favorite = Favorite(user_id=user_id, recipe_id=recipe_id)
    db.add(favorite)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        # Either related row missing or unique violation; return None for idempotency
        return None
    db.refresh(favorite)
    return favorite


# PUBLIC_INTERFACE
def remove_favorite(db: Session, *, user_id: int, recipe_id: int) -> bool:
    """
    Remove a recipe from user's favorites.

    Args:
        db: Active SQLAlchemy session.
        user_id: ID of the user.
        recipe_id: ID of the recipe.

    Returns:
        True if removed or not existing, False only on error.
    """
    stmt = delete(Favorite).where(Favorite.user_id == user_id, Favorite.recipe_id == recipe_id)
    db.execute(stmt)
    db.commit()
    return True


# PUBLIC_INTERFACE
def list_favorites_by_user(
    db: Session,
    *,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> List[Recipe]:
    """
    List a user's favorite recipes with pagination.

    Args:
        db: Active SQLAlchemy session.
        user_id: ID of the user.
        skip: Records to skip.
        limit: Max records to return.

    Returns:
        List of Recipe instances favorited by the user.
    """
    stmt = (
        select(Recipe)
        .join(Favorite, Favorite.recipe_id == Recipe.id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return db.execute(stmt).scalars().all()
