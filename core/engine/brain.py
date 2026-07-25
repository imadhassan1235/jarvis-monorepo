import os
import json
from groq import Groq
from dotenv import load_dotenv
from loguru import logger

# .env file se API key load karna
load_dotenv()

# Groq AI Client initialize karna
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# --- MENU CARD (Tools Definition) ---
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "Creates a new empty file in the workspace. Use this when the user asks to create a file, make a new document, or setup a new file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "The name of the file to create, including extension (e.g., 'hello.txt' or 'project/index.html')"
                    }
                },
                "required": ["filename"]
            }
        }
    }
]

def process_user_command(user_message: str) -> dict:
    logger.info(f"User said: {user_message}")
    
    try:
        # Groq API ko call karna
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile", 
            messages=[{"role": "user", "content": user_message}],
            tools=TOOLS_SCHEMA, 
            tool_choice="auto"   
        )
        
        message = response.choices[0].message
        
        # DEBUG: Terminal mein dekhne ke liye ke AI ne exactly kya bheja
        logger.info(f"AI Raw Response: {message}")

        # --- CHECK 1: Kya AI ne koi tool use kiya? ---
        if message.tool_calls:
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                logger.success(f"AI Decision: Use tool '{function_name}' with args {function_args}")
                return {
                    "action": "tool_call",
                    "tool_name": function_name,
                    "tool_args": function_args
                }
                
        # --- CHECK 2: Kya AI ne sirf normal text reply kiya? ---
        elif message.content:
            logger.success(f"AI Decision: Normal text reply")
            return {
                "action": "reply",
                "text": message.content
            }
            
        # --- CHECK 3: Agar AI ne kuch nahi bheja (Rare case) ---
        else:
            logger.warning("AI returned empty response.")
            return {"action": "error", "text": "AI ne koi response nahi diya."}
            
    except Exception as e:
        logger.error(f"Error connecting to AI Brain: {e}")
        return {"action": "error", "text": str(e)} # Ab exact error message browser mein bhi jayega