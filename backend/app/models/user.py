"""
User and Role Models
"""
from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base
from passlib.context import CryptContext

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class Role(BaseModel, Base):
    __tablename__ = "roles"

    name = Column(String(50), unique=True, nullable=False, index=True)
    permissions = Column(Text)  # JSON string of permissions
    description = Column(Text)

    # Relationships
    users = relationship("User", back_populates="role")

    def __repr__(self):
        return f"<Role(name='{self.name}')>"


class User(BaseModel, Base):
    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    is_verified = Column(Boolean, default=False)
    last_login = Column(DateTime(timezone=True))
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime(timezone=True))

    # Relationships
    role = relationship("Role", back_populates="users")
    location = relationship("Location")
    created_orders = relationship("Order", foreign_keys="[Order.created_by]", back_populates="creator")
    approved_orders = relationship("Order", foreign_keys="[Order.approved_by]", back_populates="approver")
    completed_orders = relationship("Order", foreign_keys="[Order.completed_by]", back_populates="completer")
    performed_movements = relationship("StockMovement", back_populates="performed_by")

    def set_password(self, password: str) -> None:
        """Hash and set password"""
        self.password_hash = pwd_context.hash(password)

    def check_password(self, password: str) -> bool:
        """Check if provided password matches hash"""
        return pwd_context.verify(password, self.password_hash)

    def __repr__(self):
        return f"<User(email='{self.email}', name='{self.first_name} {self.last_name}')>"