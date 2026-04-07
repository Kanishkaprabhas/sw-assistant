import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MILVUS_URI = os.getenv("MILVUS_URI")
MILVUS_TOKEN = os.getenv("MILVUS_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is not set in .env file.")
if not MILVUS_URI or not MILVUS_TOKEN:
    raise ValueError("MILVUS_URI and MILVUS_TOKEN environment variables must be set in .env file.")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is not set in .env file.")
