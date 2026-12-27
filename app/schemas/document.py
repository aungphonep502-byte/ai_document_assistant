from datetime import datetime

from pydantic import BaseModel, ConfigDict


# Define the information returned about a document
class DocumentResponse(BaseModel):
    id: int
    filename: str
    user_id: int
    uploaded_at: datetime

    # Allow Pydantic to read data from SQLAlchemy models
    model_config = ConfigDict(from_attributes=True)
