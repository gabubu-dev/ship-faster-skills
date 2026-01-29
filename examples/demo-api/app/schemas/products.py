"""Product Pydantic schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ProductBase(BaseModel):
    """Base Product schema."""
    name: str
    description: Optional[str] = None
    is_active: bool = True


class ProductCreate(ProductBase):
    """Schema for creating a Product."""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating a Product."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class ProductInDB(ProductBase):
    """Schema for Product as stored in DB."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


class ProductResponse(ProductInDB):
    """Schema for Product API responses."""
    pass
