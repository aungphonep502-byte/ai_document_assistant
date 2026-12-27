from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database.database import Base


# Message database model
class Message(Base):

    __tablename__ = "messages"

    # Unique message ID
    id = Column(Integer, primary_key=True, index=True)

    # Conversation this message belongs to
    conversation_id = Column(
        Integer,
        ForeignKey("conversations.id"),
        nullable=False
    )

    # Message type: user or assistant
    role = Column(String(20), nullable=False)

    # Question or answer content
    content = Column(Text, nullable=False)

    # Date and time when the message was created
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
