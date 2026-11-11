import uuid
from uuid6 import uuid7
from datetime import datetime

from sqlalchemy import DateTime, Text, String, Uuid, func, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Message(Base):
    __tablename__ = "messages"

    __table_args__ = (
        Index("idx_messages_chat_id_created_at", "chat_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True),primary_key=True, default=uuid7)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    chat_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("chats.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())