import asyncio
from core.tools.base import BaseTool, ToolParameters
from loguru import logger

class ToolDispatcher:
    def __init__(self):
        # Yeh dictionary (list jaisi cheez) mein saare tools rakhenge
        # Jaise: {"create_file": <FileCreatorTool ka object>}
        self.tools: dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool):
        # Manager ko naya worker mil gaya, usko list mein add karo
        self.tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")

    async def run_tool(self, tool_name: str, params: ToolParameters) -> str:
        # Manager check karega ke yeh worker mere paas hai ya nahi
        if tool_name not in self.tools:
            return f"Error: Tool '{tool_name}' not found."
        
        logger.info(f"Dispatching task to {tool_name}...")
        # Worker ko kaam do aur result ka wait karo
        result = await self.tools[tool_name].execute(params)
        return result

    async def run_multiple_tools(self, tasks: list[tuple[str, ToolParameters]]) -> list[str]:
        # Yeh JARVIS ki asli power hai: MULTI-TASKING
        # Agar 10 files banani hain, wo ek ek karke nahi, ek saath (concurrently) banayega
        coroutines = [self.run_tool(name, param) for name, param in tasks]
        results = await asyncio.gather(*coroutines)
        return list(results)