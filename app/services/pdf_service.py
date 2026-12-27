from pathlib import Path
from uuid import uuid4

import pymupdf
from fastapi import UploadFile

# For AI 
from app.rag.chunking import split_text_into_chunks
from app.rag.embeddings import embed_and_store_chunks

# Maximum file size is 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Set the uploads folder
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"


# Check the PDF file
async def validate_pdf(file: UploadFile):

    # Check if the file ends with .pdf
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are allowed")

    # Read the file
    content = await file.read()

    # Check if the file is too large
    if len(content) > MAX_FILE_SIZE:
        raise ValueError("PDF file must be smaller than 10 MB")

    # Check if it is a PDF file
    if not content.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file")

    # Try to open the PDF
    try:
        with pymupdf.open(stream=content, filetype="pdf") as pdf:

            # Check if the PDF has a password
            if pdf.is_encrypted:
                raise ValueError("Password-protected PDFs are not supported")

    except Exception as error:
        if isinstance(error, ValueError):
            raise

        raise ValueError("Unable to read this PDF file") from error

    return content


# Save the PDF file
async def save_pdf(file: UploadFile):

    # Check the PDF first
    content = await validate_pdf(file)

    # Create the uploads folder
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    # Create a new file name
    unique_filename = f"{uuid4().hex}.pdf"

    # Set where to save the file
    file_path = UPLOAD_DIR / unique_filename

    # Save the file
    file_path.write_bytes(content)

    return str(file_path)


# Get text from the PDF
def extract_text_from_pdf(file_path: str):

    extracted_text = []

    # Open the PDF file
    with pymupdf.open(file_path) as pdf:

        # Get text from each page
        for page in pdf:
            page_text = page.get_text("text", sort=True)

            extracted_text.append(page_text)

    # Join all page text together
    full_text = "\n".join(extracted_text)

    # Check if the PDF has any text
    if not full_text.strip():
        raise ValueError(
            "No readable text found in this PDF"
        )

    return full_text

# Import Path to work with file paths
from pathlib import Path


# Create a function to delete a PDF file
def delete_pdf(file_path: str):

    # Get the full file path
    pdf_path = Path(file_path).resolve()

    # Get the uploads folder path
    upload_dir = UPLOAD_DIR.resolve()

    # Check if the file is inside the uploads folder
    try:
        pdf_path.relative_to(upload_dir)
    except ValueError:

        # Show an error if the file is outside the folder
        raise ValueError("Invalid PDF file path")

    # Check if the file exists
    if pdf_path.exists():

        # Delete the PDF file
        pdf_path.unlink()    

# For AI 
# Process the PDF and store its text embeddings
def process_pdf(file_path: str):

    # Extract text from the PDF
    extracted_text = extract_text_from_pdf(file_path)

    # Split the extracted text into smaller chunks
    chunks = split_text_into_chunks(extracted_text)

    # Generate embeddings and store the chunks
    total_chunks = embed_and_store_chunks(chunks)

    # Return the extracted text and chunk count
    return extracted_text, total_chunks        