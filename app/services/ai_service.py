# Import tools
import os

# Import OpenAI
from openai import OpenAI

# Load environment variables
from dotenv import load_dotenv


# Load settings from .env
load_dotenv()

# Get the OpenAI API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Get the AI model name
OPENAI_CHAT_MODEL = os.getenv(
    "OPENAI_CHAT_MODEL",
    "gpt-4o-mini"
)

# Connect to OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)


# Send the question and PDF information to AI
def generate_answer(question: str, context: str):

    # Send the request to OpenAI
    response = client.responses.create(

        # Choose the AI model
        model=OPENAI_CHAT_MODEL,

        # Tell AI how to answer
        instructions=(
            "Answer the user's question using the provided PDF information. "
            "If the answer is not in the PDF information, "
            "say that you cannot find the answer in the document. "
            "Do not make up information."
        ),

        # Send the PDF information and user's question
        input=f"""
        PDF Information:
        {context}

        User Question:
        {question}
        """
    )

    # Return the AI answer
    return response.output_text
