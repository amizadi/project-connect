"""
User API routes.

This module defines all user-related API endpoints including
CRUD operations and user management functionality.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Dict, Any
from sqlalchemy.orm import Session
from models.user_models import UserCreate, UserUpdate, UserResponse, UserListResponse
from services.user_service import UserService, get_user_service
from database.connection import get_db_or_none

# Create router instance with prefix and tags for organization
router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "Not found"}}
)


@router.post("/", 
             response_model=Dict[str, Any],
             status_code=status.HTTP_201_CREATED,
             summary="Create a new user",
             description="Create a new user with the provided information")
async def create_user(
    user_data: UserCreate,
    db = Depends(get_db_or_none)
) -> Dict[str, Any]:
    """
    Create a new user.
    
    Args:
        user_data: User creation data
        user_service: Injected user service
        
    Returns:
        Success message with user ID
    """
    user_service = get_user_service(db)
    try:
        result = await user_service.create_user(user_data)
        if result.get("status") == "error":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("message")
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/{user_id}",
           response_model=Dict[str, Any],
           summary="Get user by ID",
           description="Retrieve a specific user by their ID")
async def get_user(
    user_id: int,
    db = Depends(get_db_or_none)
) -> Dict[str, Any]:
    """
    Get a user by ID.
    
    Args:
        user_id: The user's ID
        user_service: Injected user service
        
    Returns:
        User data
    """
    user_service = get_user_service(db)
    result = await user_service.get_user_by_id(user_id)
    
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result.get("message")
        )
    
    return result


@router.put("/{user_id}",
           response_model=Dict[str, Any],
           summary="Update user",
           description="Update user information")
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db = Depends(get_db_or_none)
) -> Dict[str, Any]:
    """
    Update a user.
    
    Args:
        user_id: The user's ID
        user_data: Updated user data
        user_service: Injected user service
        
    Returns:
        Success message
    """
    user_service = get_user_service(db)
    result = await user_service.update_user(user_id, user_data)
    
    if result.get("status") == "error":
        status_code = status.HTTP_404_NOT_FOUND if "not found" in result.get("message", "").lower() else status.HTTP_400_BAD_REQUEST
        raise HTTPException(
            status_code=status_code,
            detail=result.get("message")
        )
    
    return result


@router.delete("/{user_id}",
              response_model=Dict[str, Any],
              summary="Delete user",
              description="Delete a user by ID")
async def delete_user(
    user_id: int,
    db = Depends(get_db_or_none)
) -> Dict[str, Any]:
    """
    Delete a user.
    
    Args:
        user_id: The user's ID
        user_service: Injected user service
        
    Returns:
        Success message
    """
    user_service = get_user_service(db)
    result = await user_service.delete_user(user_id)
    
    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result.get("message")
        )
    
    return result


@router.get("/",
           response_model=Dict[str, Any],
           summary="List users",
           description="Get a paginated list of users")
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    db = Depends(get_db_or_none)
) -> Dict[str, Any]:
    """
    List users with pagination.
    
    Args:
        page: Page number (default: 1)
        per_page: Items per page (default: 10, max: 100)
        user_service: Injected user service
        
    Returns:
        Paginated list of users
    """
    user_service = get_user_service(db)
    result = await user_service.list_users(page, per_page)
    return result