"""
Stock Movement Model (Audit Trail)
"""
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class StockMovement(BaseModel, Base):
    __tablename__ = "stock_movements"

    inventory_id = Column(UUID(as_uuid=True), ForeignKey("inventory.id"), nullable=False)
    movement_type = Column(String(20), nullable=False, index=True)  # receipt, issue, transfer_in, transfer_out, adjustment, cycle_count
    quantity_change = Column(Numeric(15, 3), nullable=False)  # positive for in, negative for out
    reference_type = Column(String(50), nullable=True)  # order, po, adjustment, etc.
    reference_id = Column(UUID(as_uuid=True), nullable=True)  # FK to orders, adjustments, etc.
    reference_number = Column(String(50), nullable=True)  # human-readable reference
    notes = Column(Text)
    performed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    performed_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    inventory = relationship("Inventory", back_populates="movements")
    performer = relationship("User", back_populates="performed_movements")

    def __repr__(self):
        return f"<StockMovement(inventory_id='{self.inventory_id}', type='{self.movement_type}', qty_change={self.quantity_change})>"