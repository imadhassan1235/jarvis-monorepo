import asyncio
from loguru import logger

# Sab parts ko import kar rahe hain
from core.voice.listener import listen
from core.voice.speaker import speak
from core.engine.brain import process_user_command
from core.tools.base import FileCreatorTool, ToolParameters
from core.engine.dispatcher import ToolDispatcher

async def main_loop():
    logger.info("Initializing JARVIS Systems...")
    
    # Tools aur Dispatcher ready karna
    dispatcher = ToolDispatcher()
    file_tool = FileCreatorTool(base_directory="./workspace")
    dispatcher.register_tool(file_tool)
    
    print("\n" + "="*50)
    print("   JARVIS PERSONAL ASSISTANT - VOICE MODE")
    print("="*50)
    await speak("JARVIS online. Press Enter to speak, or type 'exit' to quit.")
    
    while True:
        # 1. User se wait karna
        user_input = input("\n[Press ENTER to speak... or type 'exit']: ")
        
        if user_input.lower() == 'exit':
            await speak("Shutting down systems. Goodbye sir.")
            break
            
        # 2. Sunna (Listen)
        print("🎤 Listening...")
        user_text = await listen()
        
        if not user_text:
            print("❌ Mujhe kuch sunai nahi diya. Dubara try karein.")
            continue
            
        print(f"🧠 You said: {user_text}")
        
        # 3. Sochna (Brain)
        print("⚙️ Processing...")
        brain_decision = process_user_command(user_text)
        
        reply_text = ""
        
        # 4. Kaam karna (Action)
        if brain_decision.get("action") == "tool_call":
            tool_name = brain_decision["tool_name"]
            tool_args = brain_decision["tool_args"]
            
            if tool_name == "create_file":
                filename = tool_args.get("filename")
                try:
                    params = ToolParameters(target_path=filename)
                    result = await dispatcher.run_tool("create_file", params)
                    reply_text = f"Sir, maine {filename} naam ki file successfully create kar di hai."
                except Exception as e:
                    reply_text = f"Sir, file banate waqt error aayi: {str(e)}"
                    
        elif brain_decision.get("action") == "reply":
            reply_text = brain_decision["text"]
            
        else:
            reply_text = "Sir, mujhe samajh nahi aaya."
            
        # 5. Bolna (Speak)
        print(f"🤖 JARVIS: {reply_text}")
        await speak(reply_text)

# Main function ko run karna
if __name__ == "__main__":
    asyncio.run(main_loop())