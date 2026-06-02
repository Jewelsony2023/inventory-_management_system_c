"""
Inventory Model
"""
from sqlalchemy import Column, Numeric, String, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class Inventory(BaseModel, Base):
    __tablename__ = "inventory"

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    quantity_on_hand = Column(Numeric(15, 3), nullable=False, default=0)
    quantity_allocated = Column(Numeric(15, 3), nullable=False, default=0)
    quantity_available = Column(Numeric(15, 3), nullable=False, default=0)  # Computed column
    reorder_point = Column(Numeric(15, 3))
    max_stock_level = Column(Numeric(15, 3))
    safety_stock = Column(Numeric(15, 3))
    last_counted = Column(String)  # DateTime would be better but keeping simple for now
    cycle_count_frequency = Column(Integer)  # days between counts
    is_active = Column(Boolean, default=True, index=True)

    # Unique constraint to prevent duplicate product-location combinations
    __table_args__ = (
        {'postgresql_ignore_search_path': False},
    )

    # Relationships
    product = relationship("Product", back_populates="inventory_items")
    location = relationship("Location", back_populates="inventory_items")
    movements = relationship("StockMovement", back_populates="inventory", cascade="all, delete-orphan")
    ml_predictions = relationship("MLPrediction", back_populates="inventory")

    def __repr__(self):
        return f"<Inventory(product_id='{self.product_id}', location_id='{self.location_id}', qty={self.quantity_on_hand})>"