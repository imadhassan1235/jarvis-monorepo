from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from loguru import logger

# Phase 1 ke tools aur dispatcher
from core.tools.base import FileCreatorTool, ToolParameters
from core.engine.dispatcher import ToolDispatcher

# Phase 3 ka naya Brain (LLM)
from core.engine.brain import process_user_command

# --- FASTAPI APP INITIALIZATION ---
app = FastAPI(
    title="JARVIS API",
    description="Backend API for my personal AI Agent",
    version="0.2.0" # Version update ki
)

# Dispatcher aur Tools ready karna
dispatcher = ToolDispatcher()
file_tool = FileCreatorTool(base_directory="./workspace")
dispatcher.register_tool(file_tool)

# --- API ROUTES ---

@app.get("/")
async def root():
    return {"message": "JARVIS Online. Brain is active, sir.", "status": "active"}

# Phase 2 wala purana endpoint (agar aap swagger se use karna chahein)
class CreateFileRequest(BaseModel):
    filename: str

@app.post("/api/tools/create-file")
async def api_create_file(request: CreateFileRequest):
    try:
        params = ToolParameters(target_path=request.filename)
        result = await dispatcher.run_tool("create_file", params)
        return {"success": True, "message": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- PHASE 3: THE CHAT ENDPOINT ---
class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Yeh endpoint user ka message sunta hai, Brain (LLM) ko bhejta hai, 
    aur agar Brain tool use karne ke bole toh tool chala deta hai.
    """
    user_message = request.message
    
    # 1. Brain se poocho ke user kya chahta hai
    brain_decision = process_user_command(user_message)
    
    # 2. Agar Brain ne koi Tool chalane ko kaha
    if brain_decision.get("action") == "tool_call":
        tool_name = brain_decision["tool_name"]
        tool_args = brain_decision["tool_args"]
        
        # Abhi ke liye sirf 'create_file' tool handle kar rahe hain
        if tool_name == "create_file":
            filename = tool_args.get("filename")
            try:
                # Phase 1 ka logic use karna
                params = ToolParameters(target_path=filename)
                result = await dispatcher.run_tool("create_file", params)
                
                # Tool chal gaya, ab user ko friendly reply bhejo
                return {
                    "response": f"Sir, maine '{filename}' naam ki file successfully create kar di hai workspace ke andar."
                }
            except ValueError as e:
                return {"response": f"Sir, security error: {str(e)}"}
                
    # 3. Agar Brain ne sirf normal baat karni hai (koi tool nahi chalana)
    elif brain_decision.get("action") == "reply":
        return {"response": brain_decision["text"]}
        
    # 4. Agar koi error aaye
    elif brain_decision.get("action") == "error":
        return {"response": f"Sir, error aagaya: {brain_decision.get('text', 'Unknown error')}"}
    
    else:
        return {"response": "Sir, kuch gadbad ho gayi brain mein."}