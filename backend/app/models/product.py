"""
Product/SKU Model
"""
from sqlalchemy import Column, String, Boolean, Text, Numeric, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class Product(BaseModel, Base):
    __tablename__ = "products"

    sku = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(100), index=True)
    brand = Column(String(100))
    unit_of_measure = Column(String(20), nullable=False)  # pcs, kg, liters, etc.
    weight = Column(Numeric(10, 3))  # in kg
    dimensions = Column(JSON)  # {length: x, width: y, height: z, unit: 'cm'}
    is_active = Column(Boolean, default=True, index=True)

    # Foreign keys
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    # Relationships
    creator = relationship("User", foreign_keys=[created_by])
    updater = relationship("User", foreign_keys=[updated_by])
    inventory_items = relationship("Inventory", back_populates="product", cascade="all, delete-orphan")
    order_items = relationship("OrderItem", back_populates="product")
    ml_predictions = relationship("MLPrediction", back_populates="product")

    def __repr__(self):
        return f"<Product(sku='{self.sku}', name='{self.name}')>"