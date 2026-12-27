from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database.database import Base


# Conversation database model
class Conversation(Base):

    __tablename__ = "conversations"

    # Unique conversation ID
    id = Column(Integer, primary_key=True, index=True)

    # Conversation title
    title = Column(String(255), nullable=False)

    # User who owns this conversation
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # PDF used in this conversation
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    # Date and time when the conversation was created
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
