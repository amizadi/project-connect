"""
Pydantic models for User-related API requests and responses.

These models define the structure and validation for user data
throughout the application.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user model with common fields."""
    first_name: str = Field(..., min_length=1, max_length=100, description="User's first name")
    last_name: str = Field(..., min_length=1, max_length=100, description="User's last name")
    national_id: str = Field(..., min_length=1, max_length=50, description="User's national ID")
    phone_number: str = Field(..., min_length=1, max_length=20, description="User's phone number")
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")


class UserCreate(UserBase):
    """Model for creating a new user."""
    password: str = Field(..., min_length=6, description="User's password")


class UserUpdate(BaseModel):
    """Model for updating user information."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    national_id: Optional[str] = Field(None, min_length=1, max_length=50)
    phone_number: Optional[str] = Field(None, min_length=1, max_length=20)
    username: Optional[str] = Field(None, min_length=3, max_length=50)


class UserResponse(UserBase):
    """Model for user response data."""
    id: int = Field(..., description="User's unique identifier")
    created_at: Optional[datetime] = Field(None, description="User creation timestamp")
    
    class Config:
        # This allows the model to work with ORM objects
        from_attributes = True


class UserListResponse(BaseModel):
    """Model for paginated user list response."""
    users: list[UserResponse]
    total: int
    page: int
    per_page: int