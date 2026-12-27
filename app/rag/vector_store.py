# Import NumPy
import numpy as np


# Store PDF text and numbers
vector_store = []


# Check how similar two texts are
# vector1 = Embedding of the user's question.
# vector2 = Embedding of a PDF text chunk.
def calculate_similarity(vector1, vector2): # second 

    # Change the lists into NumPy arrays
    vector1 = np.array(vector1)
    vector2 = np.array(vector2)

    # Avoid division by zero
    denominator = (
        np.linalg.norm(vector1) * np.linalg.norm(vector2)
    )

    if denominator == 0:
        return 0.0
    # Get the similarity score
    similarity = np.dot(vector1, vector2) / (
        np.linalg.norm(vector1) * np.linalg.norm(vector2)
    )

    # Return the score
    return float(similarity)


# Save PDF text and numbers
# need two parameters 
def add_documents(chunks, embeddings, user_id, document_id):  # first 

    # Check if both lists have the same number of items
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings must have the same length")

    # Go through each text and its numbers
    for chunk, embedding in zip(chunks, embeddings):

        # Save the text and numbers together
        vector_store.append({
            "text": chunk,
            "embedding": embedding,
            "user_id": user_id,
            "document_id": document_id
        })
    print("Adding PDF chunks:")
    print("User ID:", user_id)
    print("Document ID:", document_id)
    print("Number of chunks:", len(chunks))    


# Find text that matches the question
# query_embedding = The user's question converted into numbers.
# top_k=3 = Return only the 3 best matches.
def search_documents(query_embedding, user_id, document_id, top_k=3): # third 
    print("Searching PDF:")
    print("Total stored chunks:", len(vector_store))
    print("User ID:", user_id)
    print("Document ID:", document_id)
    # Store the results
    results = []

    # Check every PDF text
    for document in vector_store:  # from def add_documents

        # # Skip documents that do not match
        if document["user_id"] != user_id:
            continue
        # Skip other documents
        if document["document_id"] != document_id:
            continue
        # Compare the question with the PDF text
        similarity = calculate_similarity(  # def calculate_similarity
            query_embedding,
            document["embedding"]
        )

        # Save the text and its score
        results.append({
            "text": document["text"],
            "score": similarity
        })

    # Put the best matches first
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )
    # Show how many matching chunks were found
    print("Number of matching results:", len(results))
    
    # Return the top 3 matches
    return results[:top_k]


# Remove chunks belonging to a document
def delete_document_vectors(user_id, document_id):

    # Check every stored chunk
    for document in vector_store[:]:

        # Find chunks belonging to this user and document
        if (
            document["user_id"] == user_id
            and document["document_id"] == document_id
        ):
            # Remove the chunk
            vector_store.remove(document)
