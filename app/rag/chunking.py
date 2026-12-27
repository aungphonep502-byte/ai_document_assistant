# Create a function to split PDF text into small parts
def split_text_into_chunks(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
):

    # Check if the text is empty
    if not text or not text.strip():
        return []

    # Check if the chunk size is valid
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    # Check if the overlap is valid
    if chunk_overlap < 0:
        raise ValueError("Chunk overlap cannot be negative")

    # Make sure overlap is smaller than chunk size
    if chunk_overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size")

    # Create an empty list to store the parts.
    chunks = []

    # Start from the first character.
    start = 0

    # Count all characters.
    text_length = len(text)

    # Keep working until the end of the text.
    while start < text_length:

        # Find where this part should end.
        end = min(start + chunk_size, text_length)

        # Get one chunk
        chunk = text[start:end].strip()

        # Add that one chunk to the chunk list
        if chunk:
            chunks.append(chunk)

        # Move forward to get the next chunk
        start += chunk_size - chunk_overlap

    # Return all chunks
    return chunks