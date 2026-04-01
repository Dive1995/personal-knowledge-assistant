# 🧠 Personal Knowledge Assistant

An AI-powered assistant that combines a custom RAG pipeline with agent-based reasoning and persistent memory.

It can answer questions using your documents and recall past conversations to provide context-aware responses.

---

## 🚀 What it does

- Retrieves information from uploaded documents (RAG)
- Remembers past conversations using SQLite
- Uses an agent to decide when to use memory or document retrieval

---

## 🏗️ Tech Stack

- Gemini (LLM + Embeddings)
- Pinecone (Vector Database)
- LangChain (Agent)
- SQLite (Memory via MCP server)
- Python

---

## ⚙️ How it works

1. User sends a query  
2. Agent decides:
   - Use RAG → fetch from Pinecone  
   - Use Memory → fetch from SQLite  
3. Gemini generates the final response  

---

## Environment variables

Create a .env file and add:

GEMINI_API_KEY=your_key
PINECONE_API_KEY=your_key
