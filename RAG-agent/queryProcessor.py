from embedder import embed_user_query
from llm import query_llm_with_context
from vectorStore import search_in_pinecone

# user question - input
user_query = input("You: ")

# embed question
embeded_user_query = embed_user_query(user_query)

# lookup in pinecone and get top 5 results
context = search_in_pinecone(embeded_user_query)

# pass the question and conetxt to LLM
response = query_llm_with_context(user_query, context)

print(response)