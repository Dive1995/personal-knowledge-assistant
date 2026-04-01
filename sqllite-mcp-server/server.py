import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("chat-history-server", host="127.0.0.1", port=8000)

DB_PATH = "chat_history.db"
conn = sqlite3.connect(DB_PATH)


@mcp.tool()
def save_message(session_id: str, role: str, message: str) -> str:
    """Save a single chat message"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO chat_history (session_id, role, message) VALUES (?, ?, ?)",
        (session_id, role, message)
    )
    conn.commit()
    conn.close()
    return "saved"

@mcp.tool()
def get_history(session_id: str) -> list:
    """Get all messages for a session"""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT role, message FROM chat_history WHERE session_id = ? ORDER BY created_at ASC",
        (session_id,)
    ).fetchall()
    conn.close()
    return rows  # list of (role, message) tuples

@mcp.tool()
def list_sessions() -> list:
    """Get all unique session IDs"""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT DISTINCT session_id FROM chat_history ORDER BY MIN(created_at) DESC"
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]

@mcp.tool()
def search_history(keyword: str) -> list:
    """Search across all past chat messages containing a keyword.
    Use this when the user asks about something from a previous conversation.
    Trigger phrases: 'last time', 'we talked about', 'do you remember', 
    'in a previous chat', 'what did we discuss about'"""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        """SELECT session_id, role, message, created_at 
           FROM chat_history 
           WHERE message LIKE ?
           ORDER BY created_at DESC""",
        (f"%{keyword}%",)
    ).fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    mcp.run(transport="sse")