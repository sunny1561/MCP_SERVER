from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.agent.graph import graph
from langchain_core.messages import HumanMessage

app = FastAPI(title="Flight Booking Agent API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import uuid
from datetime import datetime

from typing import Optional

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

# In-memory session storage
# { session_id: { "title": str, "messages": [], "created_at": str } }
sessions = {}

@app.post("/sessions")
async def create_session():
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "title": "New Journey", 
        "messages": [], 
        "created_at": datetime.now().isoformat()
    }
    return {"session_id": session_id, "title": "New Journey"}

@app.get("/sessions")
async def get_sessions():
    return sorted(
        [{"id": k, "title": v["title"], "created_at": v.get("created_at")} for k, v in sessions.items()],
        key=lambda x: x["created_at"] or "",
        reverse=True
    )

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Serialize messages for frontend
    msgs = []
    for m in sessions[session_id]["messages"]:
        role = "user" if isinstance(m, HumanMessage) else "assistant"
        content = m.content
        if isinstance(content, list):
            text_content = ""
            for block in content:
                if isinstance(block, dict) and "text" in block:
                    text_content += block["text"]
                elif hasattr(block, "text"):
                    text_content += block.text
                else:
                    text_content += str(block)
            content = text_content
        msgs.append({"role": role, "content": content})
    return {"messages": msgs}

@app.post("/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id
    
    # Create session if missing or invalid
    if not session_id or session_id not in sessions:
        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            "title": "New Journey", 
            "messages": [], 
            "created_at": datetime.now().isoformat()
        }
    
    session = sessions[session_id]
    
    try:
        # Update title if it's the first user message
        if not session["messages"]:
            session["title"] = request.message[:30] + ("..." if len(request.message) > 30 else "")

        # Add user message to history
        user_msg = HumanMessage(content=request.message)
        session["messages"].append(user_msg)
        
        # Run the graph with full history
        result = await graph.ainvoke({"messages": session["messages"]})
        
        # Update history with the result
        session["messages"] = result["messages"]
        
        # Get the last message (AI response)
        last_message = session["messages"][-1]
        
        content = last_message.content
        if isinstance(content, list):
            text_content = ""
            for block in content:
                if isinstance(block, dict) and "text" in block:
                    text_content += block["text"]
                elif hasattr(block, "text"):
                    text_content += block.text
                else:
                    text_content += str(block)
            content = text_content
        
        print(f"\n--- User Query (Session {session_id}) ---\n{request.message}\n")
        print(f"--- Agent Response ---\n{content}\n----------------------\n")
        
        return {"response": content, "session_id": session_id}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
