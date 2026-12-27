from pydantic import BaseModel


# Define the user's question
class ChatRequest(BaseModel):

    document_id: int
    question: str

    # Existing conversation ID (optional)
    conversation_id: int | None = None


# Define the AI answer
class ChatResponse(BaseModel):

    document_id: int
    conversation_id: int
    question: str
    answer: str
