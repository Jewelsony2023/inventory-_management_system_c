"""
Customer Model
"""
from sqlalchemy import Column, String, Boolean, Text, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class Customer(BaseModel, Base):
    __tablename__ = "customers"

    code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    contact_person = Column(String(255))
    email = Column(String(255))
    phone = Column(String(20))
    address = Column(Text)
    tax_id = Column(String(50))
    credit_limit = Column(Numeric(15, 2))
    payment_terms = Column(String(100))
    is_active = Column(Boolean, default=True, index=True)

    # Relationships
    orders = relationship("Order", back_populates="customer")

    def __repr__(self):
        return f"<Customer(code='{self.code}', name='{self.name}')>"