# Import tools from FastAPI
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException

# Import database tools
from sqlalchemy.orm import Session

# Import login check
from app.dependencies.auth import get_current_user

# Import database connection
from app.database.database import get_db

# Import database models
from app.models.user import User
from app.models.document import Document

from app.schemas.document import DocumentResponse
from typing import List

# Import PDF functions
from app.services.pdf_service import (
    save_pdf,
    extract_text_from_pdf,
    delete_pdf
)

from app.rag.chunking import split_text_into_chunks
from app.rag.embeddings import embed_and_store_chunks
from app.rag.vector_store import (
    delete_document_vectors
)

# Import conversation and message models
from app.models.conversation import Conversation
from app.models.message import Message

# Create the document router
router = APIRouter()


# Create an API to upload a PDF
@router.post("/upload")
async def upload_document(

    # Get the PDF file from the user
    file: UploadFile = File(...),

    # Get the logged-in user
    current_user: User = Depends(get_current_user),

    # Get the database session
    db: Session = Depends(get_db)
):
    file_path = None
    new_document = None

    try:
        # Save the PDF file
        file_path = await save_pdf(file)

        # Get text from the PDF
        extracted_text = extract_text_from_pdf(file_path)

        # Create a new document record
        new_document = Document(
            filename=file.filename,
            file_path=file_path,
            extracted_text=extracted_text,
            user_id=current_user.id
        )

        # Add the document to the database
        db.add(new_document)

        # Save the changes
        db.commit()

        # Get the saved document information
        db.refresh(new_document)

        # Split PDF text into smaller sections
        chunks = split_text_into_chunks(extracted_text)

        # Create embeddings and store them
        total_chunks = embed_and_store_chunks(
            chunks,
            current_user.id,
            new_document.id
        )

        # Return the upload result
        return {
            "message": "PDF uploaded and saved successfully",
            "document_id": new_document.id,
            "filename": new_document.filename,
            "user_id": new_document.user_id,
            "total_chunks": total_chunks,
            "uploaded_at": new_document.uploaded_at
        }

    except ValueError as error:

        # Cancel database changes
        db.rollback()

        # Remove stored vectors
        if new_document and new_document.id:
            delete_document_vectors(
                current_user.id,
                new_document.id
            )

            # Delete the document record
            db.query(Document).filter(
                Document.id == new_document.id,
                Document.user_id == current_user.id
            ).delete()
            db.commit()

        # Delete the saved PDF if processing failed
        if file_path:
            delete_pdf(file_path)

        # Return an error if the PDF is not valid
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        # Cancel database changes if something goes wrong
        db.rollback()

        # Remove stored vectors and document record
        if new_document and new_document.id:
            delete_document_vectors(
                current_user.id,
                new_document.id
            )

            db.query(Document).filter(
                Document.id == new_document.id,
                Document.user_id == current_user.id
            ).delete()
            db.commit()

        # Delete the saved PDF if something went wrong
        if file_path:
            delete_pdf(file_path)

        # Return a server error
        raise HTTPException(
            status_code=500,
            detail="Failed to upload and save document"
        )


# Create an API to get the user's documents
@router.get("/", response_model=List[DocumentResponse])
def get_my_documents(

    # Get the database connection
    db: Session = Depends(get_db),

    # Get the logged-in user
    current_user: User = Depends(get_current_user)
):

    # Find documents uploaded by this user
    documents = db.query(Document).filter(
        Document.user_id == current_user.id
    ).order_by(Document.id.desc()).all()

    # Return the user's documents
    return documents


# Create an API to delete a user's PDF
@router.delete("/{document_id}")
def delete_document(

    # Get the document ID from the URL
    document_id: int,

    # Get the logged-in user
    current_user: User = Depends(get_current_user),

    # Get the database connection
    db: Session = Depends(get_db)
):

    # Find the document belonging to this user
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()

    # Return an error if the document does not exist
    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # Save the PDF path before deleting the record
    file_path = document.file_path

    try:

        # Find conversations belonging to this PDF
        conversation_ids = db.query(Conversation.id).filter(
            Conversation.document_id == document_id
        )

        # Delete messages belonging to these conversations
        db.query(Message).filter(
            Message.conversation_id.in_(conversation_ids)
        ).delete(synchronize_session=False)

        # Delete conversations belonging to this PDF
        db.query(Conversation).filter(
            Conversation.document_id == document_id
        ).delete(synchronize_session=False)

        # Delete the document record
        db.delete(document)

        # Save all database changes
        db.commit()

    except Exception:

        # Cancel database changes if something goes wrong
        db.rollback()

        # Return a server error
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document from database"
        )

    # Remove stored AI vectors
    delete_document_vectors(
        current_user.id,
        document_id
    )

    # Delete the physical PDF file
    try:
        delete_pdf(file_path)

    except Exception:
        # The database is already deleted, but the PDF needs cleanup
        raise HTTPException(
            status_code=500,
            detail="Document deleted from database, but PDF file cleanup failed"
        )

    # Return a success message
    return {
        "message": "Document and related chat history deleted successfully",
        "document_id": document_id
    }
