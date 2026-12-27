from datetime import datetime
from pydantic import BaseModel, ConfigDict


# Define the message information
class MessageResponse(BaseModel):

    # Allow data from database models
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    created_at: datetime


# Define the conversation information
class ConversationResponse(BaseModel):

    # Allow data from database models
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    document_id: int
    created_at: datetime


# Define a conversation with its messages
class ConversationDetailResponse(ConversationResponse):

    messages: list[MessageResponse]
