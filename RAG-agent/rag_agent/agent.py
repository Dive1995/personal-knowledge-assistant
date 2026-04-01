import asyncio
import os
import sys
import uuid
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

from embedder import embed_user_query
from vectorStore import search_in_pinecone

from mcp import ClientSession
from mcp.client.sse import sse_client

from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    google_api_key=os.getenv("GEMINI_API_KEY")
)

@tool("search_doc_tool", description="""Use this tool when the user asks something that might be answered 
    by the uploaded documents or PDFs. For example, use it for questions about specific 
    topics covered in the documents. Do NOT use it for general knowledge questions, 
    greetings, or things unrelated to the document content. Whenever user query has the 'based on the document/source/pdf' then use this tool""")
def search_doc_tool(user_query: str):
    print("search doc tool")
    embeded_user_query = embed_user_query(user_query)
    context = search_in_pinecone(embeded_user_query)
    return context

chat_history = []

system_content = (
    "You are a cheerful, funny and helpful assistant who helps user to understand things clearly."
    "Whenever needed use the tools that are needed, in doubt whether to use the tools always ask the user for clarification and their need"
    "You have access to past conversation history stored in a database. "
    "When a user asks about previous chats or past discussions, ALWAYS use the search_history tool to look it up."
)

MCP_URL = "http://localhost:8000/sse"

async def call_mcp(tool_name: str, args: dict):
    async with sse_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, args)
            return result.content[0].text

async def save_message(session_id: str, role: str, message: str):
    await call_mcp("save_message", {
        "session_id": session_id,
        "role": role,
        "message": message
    })

async def build_agent():
    client = MultiServerMCPClient({
        "sqlite-rag-server": {
            "url": MCP_URL,
            "transport": "sse"
        }
    })

    mcp_tools = await client.get_tools()

    agent = create_agent(
        llm,
        system_prompt=system_content,
        tools=[search_doc_tool, *mcp_tools]
    )

    return agent

async def invoke_agent(agent, user_query: str):
    response = await agent.ainvoke({
        'messages': chat_history + [HumanMessage(content=user_query)],
    })
    print(response['messages'][-1].content)
    content = response['messages'][-1].content

    if isinstance(content, list):
        text = content[0]['text']
    else:
        text = content

    return text


async def setup():
    session_id = str(uuid.uuid4())[:8] 
    agent = await build_agent()
    while True:
        query = input("You: ")
        
        if query.lower() == "exit":
            break

        chat_history.append(HumanMessage(content=query))
        response = await invoke_agent(agent, query)
        chat_history.append(AIMessage(content=response))

        await save_message(session_id, "human", query)
        await save_message(session_id, "ai", response)

if __name__ == "__main__":
    asyncio.run(setup())