from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uvicorn
from datetime import datetime

from core.agent import NexusAgent
from core.memory.memory_manager import MemoryManager
from core.learning.learning_system import LearningSystem
from core.tools.tool_registry import ToolRegistry

app = FastAPI(title="Nexus AGI Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core systems
agent = NexusAgent()
memory_manager = MemoryManager()
learning_system = LearningSystem()
tool_registry = ToolRegistry()

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    use_memory: bool = True
    use_learning: bool = True

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str
    memory_used: bool
    learning_applied: bool
    tools_used: List[str]
    metadata: Dict[str, Any]

class MemoryQuery(BaseModel):
    query: str
    limit: int = 10
    session_id: Optional[str] = None

class LearningInsight(BaseModel):
    insight: str
    category: str
    confidence: float

@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "Nexus AGI Backend",
        "version": "1.0.0",
        "capabilities": [
            "chat", "memory", "learning", "tools", "analytics"
        ]
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Retrieve relevant memories
        memories = []
        if request.use_memory:
            memories = memory_manager.retrieve_memories(
                query=request.message,
                session_id=request.session_id,
                limit=5
            )

        # Apply learning insights
        learning_context = []
        if request.use_learning:
            learning_context = learning_system.get_relevant_insights(
                context=request.message
            )

        # Process with agent
        response = agent.process(
            message=request.message,
            memories=memories,
            learning_context=learning_context,
            session_id=request.session_id
        )

        # Store interaction in memory
        if request.use_memory:
            memory_manager.store_interaction(
                session_id=request.session_id,
                user_message=request.message,
                agent_response=response["text"],
                metadata=response.get("metadata", {})
            )

        # Update learning system
        if request.use_learning:
            learning_system.learn_from_interaction(
                user_input=request.message,
                agent_output=response["text"],
                success_metrics=response.get("success_metrics", {})
            )

        return ChatResponse(
            response=response["text"],
            session_id=request.session_id,
            timestamp=datetime.utcnow().isoformat(),
            memory_used=request.use_memory,
            learning_applied=request.use_learning,
            tools_used=response.get("tools_used", []),
            metadata=response.get("metadata", {})
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/memory/query")
async def query_memory(query: MemoryQuery):
    try:
        memories = memory_manager.retrieve_memories(
            query=query.query,
            session_id=query.session_id,
            limit=query.limit
        )
        return {
            "memories": memories,
            "count": len(memories)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/memory/stats")
async def memory_stats():
    try:
        stats = memory_manager.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/learning/insights")
async def get_learning_insights():
    try:
        insights = learning_system.get_all_insights()
        return {
            "insights": insights,
            "count": len(insights)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/learning/insight")
async def add_learning_insight(insight: LearningInsight):
    try:
        result = learning_system.add_insight(
            insight=insight.insight,
            category=insight.category,
            confidence=insight.confidence
        )
        return {"success": True, "insight_id": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/learning/performance")
async def learning_performance():
    try:
        performance = learning_system.get_performance_metrics()
        return performance
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tools")
async def list_tools():
    try:
        tools = tool_registry.get_all_tools()
        return {
            "tools": tools,
            "count": len(tools)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tools/execute")
async def execute_tool(tool_name: str, parameters: Dict[str, Any]):
    try:
        result = tool_registry.execute_tool(tool_name, parameters)
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics")
async def get_analytics():
    try:
        analytics = {
            "memory": memory_manager.get_statistics(),
            "learning": learning_system.get_performance_metrics(),
            "tools": {
                "total": len(tool_registry.get_all_tools()),
                "usage": tool_registry.get_usage_stats()
            }
        }
        return analytics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/memory/clear")
async def clear_memory(session_id: Optional[str] = None):
    try:
        memory_manager.clear_memories(session_id=session_id)
        return {"success": True, "message": "Memory cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
