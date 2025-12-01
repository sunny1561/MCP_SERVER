import os
import sys
import asyncio
from typing import Annotated, Literal, TypedDict, List
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Load .env from backend directory
load_dotenv(os.path.join(os.path.dirname(__file__), "../.env"))

# Define State
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

# Define the MCP Client Wrapper
class MCPClient:
    def __init__(self):
        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=[os.path.join(os.path.dirname(__file__), "../mcp_server/server.py")],
            env=None
        )
        self.session = None
        self.exit_stack = None

    async def connect(self):
        # We need to manage the context manager manually for persistent connection
        # In a real app, you might want to handle this differently
        pass

    async def list_tools(self):
        async with stdio_client(self.server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await session.list_tools()

    async def call_tool(self, name: str, arguments: dict):
        async with stdio_client(self.server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await session.call_tool(name, arguments)

# Initialize Client
mcp_client = MCPClient()

# Define Tools for LangChain
@tool
async def search_flights(origin: str, destination: str):
    """Search for flights between origin and destination."""
    result = await mcp_client.call_tool("search_flights", {"origin": origin, "destination": destination})
    return result.content

@tool
async def book_flight(flight_id: str, passenger_name: str, email: str, phone: str):
    """Book a flight for a passenger and send a ticket via email."""
    result = await mcp_client.call_tool("book_flight", {
        "flight_id": flight_id, 
        "passenger_name": passenger_name,
        "email": email,
        "phone": phone
    })
    return result.content

@tool
async def get_flight_recommendations():
    """Get flight recommendations based on the user's booking history."""
    result = await mcp_client.call_tool("get_flight_recommendations", {})
    return result.content

tools = [search_flights, book_flight, get_flight_recommendations]

# Initialize LLM - Switched to Gemini as requested
# Using the specific model requested by user: gemini-2.5-flash
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("ERROR: GOOGLE_API_KEY not found in environment variables!")
else:
    print(f"DEBUG: GOOGLE_API_KEY found: {api_key[:5]}...{api_key[-5:]}")
    # Ensure it's in os.environ for the library to pick it up if needed
    os.environ["GOOGLE_API_KEY"] = api_key

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=api_key,
    temperature=0,
    transport="rest"
)
llm_with_tools = llm.bind_tools(tools)

# System prompt to guide the agent
SYSTEM_PROMPT = """You are a helpful flight booking assistant.
If the user asks for flights but does not specify an origin and destination, ALWAYS check `get_flight_recommendations` first.
If recommendations are returned, suggest them to the user.
If no recommendations are found or the user wants something else, ask for their origin and destination.
When booking a flight, you MUST ask for the passenger's name, email, and phone number if not already provided.
"""

# Define Nodes
async def chatbot(state: AgentState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = await llm_with_tools.ainvoke(messages)
    return {"messages": [response]}

async def tool_node(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    
    # Basic tool execution loop
    outputs = []
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        
        if tool_name == "search_flights":
            result = await search_flights.ainvoke(tool_args)
        elif tool_name == "book_flight":
            result = await book_flight.ainvoke(tool_args)
        elif tool_name == "get_flight_recommendations":
            result = await get_flight_recommendations.ainvoke(tool_args)
        else:
            result = "Error: Tool not found"
            
        outputs.append(ToolMessage(
            content=str(result),
            tool_call_id=tool_call["id"]
        ))
        
    return {"messages": outputs}

def should_continue(state: AgentState) -> Literal["tools", END]:
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        return "tools"
    return END

# Build Graph
graph_builder = StateGraph(AgentState)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", tool_node)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", should_continue)
graph_builder.add_edge("tools", "chatbot")

graph = graph_builder.compile()
