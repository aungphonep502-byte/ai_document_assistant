import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API key from .env
load_dotenv()

# Get API key
api_key = os.getenv("OPENAI_API_KEY")

# Check API key
if not api_key:
    print("API key not found!")
else:
    # Connect to OpenAI
    client = OpenAI(api_key=api_key)

    # Send a test message
    response = client.responses.create(
        model="gpt-4.1-mini",
        input="Say hello in simple English."
    )

    # Show AI response
    print(response.output_text)
