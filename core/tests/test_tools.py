import pytest
import asyncio
import os
import shutil
from core.tools.base import FileCreatorTool, ToolParameters
from core.engine.dispatcher import ToolDispatcher

# --- Setup & Cleanup ---
# Test run hone se pehle ek temporary folder banata hai, aur test khatam hone ke baad delete kar deta hai
# Taake aapka original 'workspace' folder har baar clean rahe.

@pytest.fixture
def file_tool():
    tool = FileCreatorTool(base_directory="./test_workspace")
    yield tool
    # Yeh code test ke baad chalega (Cleanup)
    if os.path.exists("./test_workspace"):
        shutil.rmtree("./test_workspace")

# --- TESTS ---

@pytest.mark.asyncio
async def test_create_file_success(file_tool):
    # Normal, sahi command
    params = ToolParameters(target_path="hello/world.txt")
    result = await file_tool.execute(params)
    
    # Check: Kya result mein 'File created' likha aaya?
    assert "File created" in result

@pytest.mark.asyncio
async def test_path_traversal_attack(file_tool):
    # Hacker ki koshish: Wo workspace se bahar jana chahta hai
    with pytest.raises(ValueError) as exc_info:
        ToolParameters(target_path="../../etc/passwd")
    
    # Check: Kya error message mein 'Security Alert' hai?
    assert "Security Alert" in str(exc_info.value)

@pytest.mark.asyncio
async def test_dispatcher_concurrent_run(file_tool):
    # Dispatcher ko test karna
    dispatcher = ToolDispatcher()
    dispatcher.register_tool(file_tool)
    
    # 2 tasks ek saath dena
    tasks = [
        ("create_file", ToolParameters(target_path="file1.txt")),
        ("create_file", ToolParameters(target_path="file2.txt")),
    ]
    
    results = await dispatcher.run_multiple_tools(tasks)
    
    # Check: Kya 2 results aaye?
    assert len(results) == 2
    # Check: Kya dono successful the?
    assert all("File created" in r for r in results)