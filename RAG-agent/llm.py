import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def query_llm_with_context(query: str, context: str):
    system_content = (
        "You are a helpful assistant for answering user queries based on provided context. "
        "Use the context to provide accurate and relevant answers. Do not make assumptions "
        "beyond the context provided. If the context does not contain enough information "
        "to answer the query, let the user know that you cannot provide an answer based on the given context."
    )

    config = types.GenerateContentConfig(
        system_instruction=system_content,
        temperature=0.4
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=f"Query: {query}\n\nContext:\n{context}",
        config=config
    )
    
    return response.text