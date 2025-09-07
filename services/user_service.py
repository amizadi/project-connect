"""
User business logic service.

This module contains all business logic related to user operations.
It acts as an intermediary between the API routes and the data layer.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from models.user_models import UserCreate, UserUpdate, UserResponse, UserListResponse
from database.connection import User
from datetime import datetime
import hashlib


class UserService:
    """
    Service class for user-related business logic.
    
    This service handles all user operations including validation,
    data processing, and coordination with the database layer.
    """
    
    def __init__(self, db: Optional[Session] = None):
        """
        Initialize the user service.
        
        Args:
            db: Database session (optional for graceful degradation)
        """
        self.db = db
    
    async def create_user(self, user_data: UserCreate) -> Dict[str, Any]:
        """
        Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            Success message with user ID
        """
        if not self.db:
            return {
                "message": "Database not available",
                "status": "error"
            }
        
        try:
            # Check if username already exists
            existing_user = self.db.query(User).filter(
                (User.username == user_data.username) |
                (User.national_id == user_data.national_id) |
                (User.phone_number == user_data.phone_number)
            ).first()
            
            if existing_user:
                return {
                    "message": "User with this username, national_id, or phone_number already exists",
                    "status": "error"
                }
            
            # Hash password (simple hash for demo - use proper hashing in production)
            hashed_password = hashlib.sha256(user_data.password.encode()).hexdigest()
            
            # Create new user
            db_user = User(
                first_name=user_data.first_name,
                last_name=user_data.last_name,
                national_id=user_data.national_id,
                phone_number=user_data.phone_number,
                username=user_data.username,
                password=hashed_password
            )
            
            self.db.add(db_user)
            self.db.commit()
            self.db.refresh(db_user)
            
            return {
                "message": "User created successfully",
                "user_id": db_user.id,
                "status": "success"
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                "message": f"Failed to create user: {str(e)}",
                "status": "error"
            }
    
    async def get_user_by_id(self, user_id: int) -> Dict[str, Any]:
        """
        Retrieve a user by ID.
        
        Args:
            user_id: The user's ID
            
        Returns:
            User data or error message
        """
        if not self.db:
            return {
                "message": "Database not available",
                "status": "error"
            }
        
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return {
                    "message": "User not found",
                    "status": "error"
                }
            
            # Convert to dict (excluding password)
            user_data = {
                "id": user.id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "national_id": user.national_id,
                "phone_number": user.phone_number,
                "username": user.username
            }
            
            return {
                "message": "User retrieved successfully",
                "user": user_data,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "message": f"Failed to retrieve user: {str(e)}",
                "status": "error"
            }
    
    async def update_user(self, user_id: int, user_data: UserUpdate) -> Dict[str, Any]:
        """
        Update user information.
        
        Args:
            user_id: The user's ID
            user_data: Updated user data
            
        Returns:
            Success message or error
        """
        if not self.db:
            return {
                "message": "Database not available",
                "status": "error"
            }
        
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return {
                    "message": "User not found",
                    "status": "error"
                }
            
            # Update only provided fields
            update_data = user_data.dict(exclude_unset=True)
            for field, value in update_data.items():
                if hasattr(user, field):
                    setattr(user, field, value)
            
            self.db.commit()
            
            return {
                "message": "User updated successfully",
                "user_id": user_id,
                "status": "success"
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                "message": f"Failed to update user: {str(e)}",
                "status": "error"
            }
    
    async def delete_user(self, user_id: int) -> Dict[str, Any]:
        """
        Delete a user.
        
        Args:
            user_id: The user's ID
            
        Returns:
            Success message or error
        """
        if not self.db:
            return {
                "message": "Database not available",
                "status": "error"
            }
        
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return {
                    "message": "User not found",
                    "status": "error"
                }
            
            self.db.delete(user)
            self.db.commit()
            
            return {
                "message": "User deleted successfully",
                "user_id": user_id,
                "status": "success"
            }
            
        except Exception as e:
            self.db.rollback()
            return {
                "message": f"Failed to delete user: {str(e)}",
                "status": "error"
            }
    
    async def list_users(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """
        List users with pagination.
        
        Args:
            page: Page number (1-indexed)
            per_page: Number of users per page
            
        Returns:
            Paginated list of users
        """
        if not self.db:
            return {
                "message": "Database not available",
                "status": "error",
                "users": [],
                "total": 0,
                "page": page,
                "per_page": per_page
            }
        
        try:
            # Get total count
            total = self.db.query(User).count()
            
            # Get paginated users (excluding passwords)
            offset = (page - 1) * per_page
            users = self.db.query(User).offset(offset).limit(per_page).all()
            
            # Convert to dict format
            users_data = []
            for user in users:
                users_data.append({
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "national_id": user.national_id,
                    "phone_number": user.phone_number,
                    "username": user.username
                })
            
            return {
                "message": "Users retrieved successfully",
                "users": users_data,
                "total": total,
                "page": page,
                "per_page": per_page,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "message": f"Failed to retrieve users: {str(e)}",
                "status": "error",
                "users": [],
                "total": 0,
                "page": page,
                "per_page": per_page
            }


# Dependency injection: Create service instance
def get_user_service(db: Optional[Session] = None) -> UserService:
    """
    Dependency provider for UserService.
    
    This function will be used with FastAPI's dependency injection system.
    It creates a UserService instance with the provided database session.
    
    Args:
        db: Database session (optional for graceful degradation)
        
    Returns:
        UserService instance configured with database session
    """
    return UserService(db=db)