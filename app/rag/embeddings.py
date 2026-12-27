from openai import OpenAI

from app.core.config import (
    OPENAI_API_KEY,
    OPENAI_EMBEDDING_MODEL
)

from app.rag.vector_store import add_documents


# Connect to OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)


# Convert text chunks into embeddings
def create_embeddings(chunks: list[str]):

    # Check whether the chunks are empty
    if not chunks:
        return []

    # Send text chunks to OpenAI
    response = client.embeddings.create(
        model=OPENAI_EMBEDDING_MODEL,
        input=chunks
    )

    # Get the embedding vectors
    embeddings = [
        item.embedding
        for item in response.data
    ]

    return embeddings


# Convert PDF chunks into embeddings and store them
def embed_and_store_chunks(
    chunks: list[str],
    user_id: int,
    document_id: int
):

    # Create embeddings for the PDF chunks
    embeddings = create_embeddings(chunks) 

    # Store the chunks and their embeddings
    add_documents(
        chunks, 
        embeddings,
         user_id,
        document_id
    ) # def add_documents from vector_store.py 

    return len(embeddings)
