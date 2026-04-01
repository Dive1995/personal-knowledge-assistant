import os
from typing import List
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBEDDING_MODEL = "gemini-embedding-2-preview"

def embed_chunks(chunks: List[str]) -> List[List[float]]:
    """Embeds chunks using Gemini's v2 embedding model"""

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=chunks,
        config={
            'task_type': "RETRIEVAL_DOCUMENT",
            'output_dimensionality': 1536,
            }
    )

    return [embedding.values for embedding in response.embeddings]

def embed_user_query(query: str):
    """Embeds user query using Gemini's v2 embedding model"""

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=query,
        config={
            'task_type': "RETRIEVAL_DOCUMENT",
            'output_dimensionality': 1536,
            }
    )

    return [embedding.values for embedding in response.embeddings]