# Import database session
from sqlalchemy.orm import Session

# Import database models
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.document import Document

# Import the embedding function
from app.rag.embeddings import create_embeddings

# Import the search function
from app.rag.vector_store import search_documents

# Import the AI answer function
from app.services.ai_service import generate_answer

# Handle errors
from fastapi import HTTPException


# Controls the question-answer process
def ask_question(
    db: Session,
    question: str,
    user_id: int,
    document_id: int,
    conversation_id: int | None = None
):

    # Check if the PDF belongs to the user
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Find an existing conversation
    if conversation_id is not None:

        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id,
            Conversation.document_id == document_id
        ).first()

        # Check if the conversation exists
        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

    else:

        # Create a new conversation
        conversation = Conversation(
            title=question[:50],
            user_id=user_id,
            document_id=document_id
        )

        db.add(conversation)

        # Get the new conversation ID
        db.flush()

    try:

        # Save the user's question
        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=question
        )

        db.add(user_message)

        # Convert the question into numbers
        question_embedding = create_embeddings([question])

        # Find relevant PDF information
        search_results = search_documents(
            question_embedding[0],
            user_id,
            document_id
        )

        # Check if any relevant information was found
        if not search_results:
            answer = "No relevant information found in your document."

        else:

            # Get the matching PDF text
            context = "\n\n".join(
                result["text"]
                for result in search_results
            )

            # Generate an answer using AI
            answer = generate_answer(
                question,
                context
            )

        # Save the AI answer
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=answer
        )

        db.add(assistant_message)

        # Save both messages in PostgreSQL
        db.commit()

        # Return the chat result
        return {
            "document_id": document_id,
            "conversation_id": conversation.id,
            "question": question,
            "answer": answer
        }

    except Exception:
        # Cancel database changes if something goes wrong
        db.rollback()
        raise
