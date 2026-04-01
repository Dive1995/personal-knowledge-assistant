import os
from typing import List
from dotenv import load_dotenv
from pinecone import Pinecone

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("rag-note")

def store_in_pinecone(chunks: List[str], embeddings: List[List[float]], namespace: str = ""):
    """Upserts Gemini embeddings and text chunks into Pinecone"""

    vectors_to_upsert = []

    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        vector_data = {
            "id": f"chunk_{i}",
            "values": embedding,
            "metadata": {
                "text": chunk,
                "chunk_index": i,
                "model": "gemini-embedding-2-preview" # Good for future-proofing
            }
        }
        vectors_to_upsert.append(vector_data)

    batch_size = 100
    try:
        for i in range(0, len(vectors_to_upsert), batch_size):
            batch = vectors_to_upsert[i : i + batch_size]
            index.upsert(vectors=batch, namespace=namespace)
        
        print(f"Successfully upserted {len(vectors_to_upsert)} vectors to namespace '{namespace}'.")
    except Exception as e:
        print(f"Failed to upsert to Pinecone: {e}")

def search_in_pinecone(embedded_query: List[float], top_k: int = 4, namespace:str = ""):
    """Lookup Gemini embeddings from Pinecone"""

    results = index.query(
        vector=embedded_query,
        top_k=top_k,
        include_metadata=True,
        namespace=namespace
    )

    print(f"Found {len(results.matches)} matches for the query")

    matched_chunks = []

    for match in results.matches:
        matched_chunks.append(match.metadata.get("text", ""))
        print(f"{match.metadata.get("text", "")}")
    
    return matched_chunks