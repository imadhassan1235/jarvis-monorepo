import os
from pathlib import Path
from abc import ABC, abstractmethod
from loguru import logger
from pydantic import BaseModel, field_validator

# --- 1. DATA VALIDATION (Security Layer) ---
class ToolParameters(BaseModel):
    target_path: str

    @field_validator('target_path')
    @classmethod
    def validate_path(cls, v: str) -> str:
        # SECURITY CHECK: Agar user ne ".." likha hai (matlab pichle folder mein jana chahta hai)
        # toh hum usko block kar denge. JARVIS sirf apne 'workspace' folder ke andar kaam karega.
        if ".." in v:
            raise ValueError("Security Alert: Path traversal detected. Relative paths outside workspace are not allowed.")
        return v

# --- 2. BASE TOOL (Blueprint for all tools) ---
class BaseTool(ABC):
    # Har tool ka naam aur description hoga
    name: str = "base_tool"
    description: str = "A base tool"

    @abstractmethod
    async def execute(self, params: ToolParameters) -> str:
        # Yeh function har tool ko lkhna padega. Abhi yeh khali hai.
        pass

# --- 3. ACTUAL TOOL (File Creator) ---
class FileCreatorTool(BaseTool):
    name = "create_file"
    description = "Creates a new empty file safely in the workspace."

    def __init__(self, base_directory: str = "./workspace"):
        self.base_directory = Path(base_directory)
        # Agar workspace folder nahi hai, toh bana do
        self.base_directory.mkdir(parents=True, exist_ok=True)

    async def execute(self, params: ToolParameters) -> str:
        try:
            # Safe path banayein
            safe_path = (self.base_directory / params.target_path).resolve()
            
            # Double Security Check
            if not str(safe_path).startswith(str(self.base_directory.resolve())):
                raise ValueError("Security violation: Attempted to write outside workspace.")

            # Folder banao agar nahi hai
            safe_path.parent.mkdir(parents=True, exist_ok=True)
            
            # File banao
            safe_path.touch()
            
            logger.info(f"Successfully created file at {safe_path}")
            return f"File created: {safe_path}"
        except Exception as e:
            logger.error(f"Failed to create file: {e}")
            return f"Error: {str(e)}"