"""
Notification Models
"""
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel, Base


class NotificationTemplate(BaseModel, Base):
    __tablename__ = "notification_templates"

    name = Column(String(100), unique=True, nullable=False, index=True)
    subject_template = Column(Text, nullable=False)
    body_template = Column(Text, nullable=False)
    channel = Column(String(20), nullable=False)  # email, sms, push, in_app
    is_active = Column(Boolean, default=True, index=True)

    # Relationships
    notifications = relationship("Notification", back_populates="template")

    def __repr__(self):
        return f"<NotificationTemplate(name='{self.name}', channel='{self.channel}')>"


class Notification(BaseModel, Base):
    __tablename__ = "notifications"

    template_id = Column(UUID(as_uuid=True), ForeignKey("notification_templates.id"), nullable=True)
    recipient_type = Column(String(20), nullable=False)  # user, role, location
    recipient_id = Column(UUID(as_uuid=True), nullable=True)  # FK to users, roles, locations
    subject = Column(Text, nullable=False)
    body = Column(Text, nullable=False)
    channel = Column(String(20), nullable=False)
    status = Column(String(20), default="pending", index=True)  # pending, sent, failed, read
    scheduled_for = Column(DateTime(timezone=True), index=True)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    read_at = Column(DateTime(timezone=True), nullable=True)
    related_entity_type = Column(String(50), nullable=True)  # order, inventory, product, etc.
    related_entity_id = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    template = relationship("NotificationTemplate", back_populates="notifications")

    def __repr__(self):
        return f"<Notification(id='{self.id}', status='{self.status}', channel='{self.channel}')>"