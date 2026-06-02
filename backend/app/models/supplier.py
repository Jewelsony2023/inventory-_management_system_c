"""
Supplier Model
"""
from sqlalchemy import Column, String, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class Supplier(BaseModel, Base):
    __tablename__ = "suppliers"

    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    contact_person = Column(String(255))
    email = Column(String(255))
    phone = Column(String(20))
    address = Column(Text)
    tax_id = Column(String(50))
    payment_terms = Column(String(100))  # Net 30, etc.
    is_active = Column(Boolean, default=True, index=True)

    # Relationships
    orders = relationship("Order", back_populates="supplier")

    def __repr__(self):
        return f"<Supplier(code='{self.code}', name='{self.name}')>"