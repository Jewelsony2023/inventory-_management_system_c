"""
Order Models
"""
from sqlalchemy import Column, String, Boolean, Numeric, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum
from app.models.base import BaseModel, Base


class OrderStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING = "pending"
    APPROVED = "approved"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class OrderPriority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class OrderType(BaseModel, Base):
    __tablename__ = "order_types"

    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text)
    requires_approval = Column(Boolean, default=False)

    # Relationships
    orders = relationship("Order", back_populates="order_type")


class Order(BaseModel, Base):
    __tablename__ = "orders"

    order_number = Column(String(50), unique=True, nullable=False, index=True)
    order_type_id = Column(UUID(as_uuid=True), ForeignKey("order_types.id"), nullable=False)
    status = Column(String(20), nullable=False, index=True)  # Using String for flexibility with enum
    priority = Column(String(10), default="normal")  # Using String for flexibility with enum
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    destination_location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=True)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    completed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    order_date = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    required_date = Column(DateTime(timezone=True), nullable=True)
    completed_date = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text)
    total_amount = Column(Numeric(15, 2))
    currency = Column(String(3), default="USD")

    # Relationships
    order_type = relationship("OrderType", back_populates="orders")
    location_from = relationship("Location", foreign_keys=[location_id], back_populates="orders_from")
    location_to = relationship("Location", foreign_keys=[destination_location_id], back_populates="orders_to")
    supplier = relationship("Supplier", back_populates="orders")
    customer = relationship("Customer", back_populates="orders")
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_orders")
    approver = relationship("User", foreign_keys=[approved_by], back_populates="approved_orders")
    completer = relationship("User", foreign_keys=[completed_by], back_populates="completed_orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Order(number='{self.order_number}', status='{self.status}')>"


class OrderItem(BaseModel, Base):
    __tablename__ = "order_items"

    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    quantity = Column(Numeric(15, 3), nullable=False)
    quantity_received = Column(Numeric(15, 3), default=0)
    quantity_shipped = Column(Numeric(15, 3), default=0)
    unit_price = Column(Numeric(10, 2))
    discount_percent = Column(Numeric(5, 2), default=0)
    tax_amount = Column(Numeric(10, 2), default=0)
    total_price = Column(Numeric(15, 2))  # Calculated: quantity * unit_price * (1 - discount/100) + tax
    received_at = Column(DateTime(timezone=True), nullable=True)
    shipped_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text)

    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

    def __repr__(self):
        return f"<OrderItem(order_id='{self.order_id}', product_id='{self.product_id}', qty={self.quantity})>"