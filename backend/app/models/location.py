"""
Location/Warehouse Model
"""
from sqlalchemy import Column, String, Boolean, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class Location(BaseModel, Base):
    __tablename__ = "locations"

    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    address = Column(Text)
    phone = Column(String(20))
    manager_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    is_active = Column(Boolean, default=True, index=True)

    # Relationships
    manager = relationship("User", foreign_keys=[manager_id])
    inventory_items = relationship("Inventory", back_populates="location", cascade="all, delete-orphan")
    movements_from = relationship("StockMovement", foreign_keys="[StockMovement.location_id]", back_populates="location_from")
    movements_to = relationship("StockMovement", foreign_keys="[StockMovement.destination_location_id]", back_populates="location_to")
    orders_from = relationship("Order", foreign_keys="[Order.location_id]", back_populates="location_from")
    orders_to = relationship("Order", foreign_keys="[Order.destination_location_id]", back_populates="location_to")

    def __repr__(self):
        return f"<Location(code='{self.code}', name='{self.name}')>"