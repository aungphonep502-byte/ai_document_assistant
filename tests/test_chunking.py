from app.rag.chunking import split_text_into_chunks


# Create sample PDF text
text = "Python is a programming language. " * 100

# Split the text into smaller chunks
chunks = split_text_into_chunks(
    text,
    chunk_size=1000,
    chunk_overlap=200
)

# Display the total number of chunks
print("Total chunks:", len(chunks))

# Display each chunk
for index, chunk in enumerate(chunks):

    print(f"\nChunk {index + 1}:")
    print(chunk)

    print("Length:", len(chunk))
