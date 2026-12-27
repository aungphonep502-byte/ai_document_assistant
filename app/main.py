from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.database.database import Base, engine
from app.models.user import User  # Register the User model
from app.models.document import Document

from app.models.conversation import Conversation # chat history 
from app.models.message import Message

from app.routes import auth

from app.routes import documents

# AI chat 
from app.routes import chat
from app.routes import documents

# Admin
from app.routes import admin
# Create database tables when the application starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Document Assistant",
    description="AI-powered PDF question answering application",
    version="1.0.0",
    lifespan=lifespan
)

# Connect authentication routes
app.include_router(auth.router)

# Connect document routes
app.include_router(documents.router, prefix="/documents", tags=["Documents"])

# Connect chat routes
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
# Connect admin routes
app.include_router(admin.router)

@app.get("/")
def home():
    return {"message": "Welcome to AI Document Assistant"}


@app.get("/database-test")
def database_test():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "PostgreSQL connection successful"
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
