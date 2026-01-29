"""Order Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class OrderBase(BaseModel):
    """Base Order schema."""
    name: str
    description: Optional[str] = None
    is_active: bool = True


class OrderCreate(OrderBase):
    """Schema for creating a Order."""
    pass


class OrderUpdate(BaseModel):
    """Schema for updating a Order."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class OrderInDB(OrderBase):
    """Schema for Order as stored in DB."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


class OrderResponse(OrderInDB):
    """Schema for Order API responses."""
    pass
