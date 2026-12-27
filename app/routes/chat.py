from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

# Import login check
from app.dependencies.auth import get_current_user

# Import database connection
from app.database.database import get_db

# Import database models
from app.models.user import User
from app.models.document import Document

# Import chat schemas
from app.schemas.chat import ChatRequest, ChatResponse

# Import chat function
from app.services.chat_service import ask_question

from app.models.conversation import Conversation # Chat history 
from app.schemas.message import ConversationResponse # Chat history 
# Create the chat router
router = APIRouter()


# Create an API to ask questions about a PDF
@router.post("/ask", response_model=ChatResponse)
def chat_with_document(
    # ChatRequest – Defines what information the user must send.
    request: ChatRequest,

    # Get the logged-in user
    current_user: User = Depends(get_current_user),

    # Get the database connection
    db: Session = Depends(get_db)
):

    # Find the selected user's document
    document = db.query(Document).filter(
        Document.id == request.document_id,
        Document.user_id == current_user.id
    ).first()

    # Check if the document exists
    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:
        # Get the AI answer
        answer = ask_question(
            db=db,
            question=request.question,
            user_id=current_user.id,
            document_id=document.id,
            conversation_id=request.conversation_id
    )

        # Return the answer
        return ChatResponse(
            document_id=document.id,
            conversation_id=answer["conversation_id"],
            question=request.question,
            answer=answer["answer"]
        )

    except HTTPException:
        raise

    except Exception:
        # Return an error if something goes wrong
        raise HTTPException(
            status_code=500,
            detail="Failed to generate AI answer"
        )    


# Get all conversations of the logged-in user
@router.get("/history", response_model=list[ConversationResponse])
def get_chat_history(

    # Get the logged-in user
    current_user: User = Depends(get_current_user),

    # Get the database connection
    db: Session = Depends(get_db)
):

    # Find the user's conversations
    conversations = db.query(Conversation).filter(
        Conversation.user_id == current_user.id
    ).order_by(
        Conversation.created_at.desc()  # descending order 
    ).all()

    # Return the conversation list
    return conversations
