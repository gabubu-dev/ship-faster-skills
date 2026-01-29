"""Order database model."""

from sqlalchemy import Column, String, Text, Boolean, Float, Integer

from app.models.base import BaseModel


class Order(BaseModel):
    """Order model."""
    __tablename__ = "orders"
    
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Add your custom fields here
    # count = Column(Integer, default=0)
    # value = Column(Float, default=0.0)
