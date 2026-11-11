import uuid
from uuid6 import uuid7
from datetime import datetime

from sqlalchemy import DateTime, String, Uuid, func, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Chat(Base):
    __tablename__ = "chats"

    __table_args__ = (
        Index("idx_chats_user_activity", "user_id", "last_activity_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True),primary_key=True, default=uuid7)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    last_activity_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())