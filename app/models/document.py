from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func

from app.database.database import Base


# Document database model
class Document(Base):

    __tablename__ = "documents"

    # Unique document ID
    id = Column(Integer, primary_key=True, index=True)

    # Original PDF filename
    filename = Column(String(255), nullable=False)

    # Location of the saved PDF
    file_path = Column(String(500), nullable=False)

    # Extracted text from the PDF
    extracted_text = Column(Text, nullable=False)

    # User who uploaded this document
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Date and time when the document was uploaded
    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
