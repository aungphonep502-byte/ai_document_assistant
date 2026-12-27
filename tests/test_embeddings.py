from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

from app.rag.embeddings import create_embeddings


def test_create_embeddings():

    # Test text chunks
    chunks = [
        "Python is a programming language.",
        "FastAPI is a Python web framework."
    ]

    # Convert text chunks into embeddings
    embeddings = create_embeddings(chunks)

    # Check the results
    assert len(embeddings) == 2
    assert len(embeddings[0]) == 1536

    print("Number of embeddings:", len(embeddings))
    print("Dimensions:", len(embeddings[0]))

    print("Embeddings created successfully!")
