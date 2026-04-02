import pathlib
import os
import sys
from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

AGENT_MODEL = "ollama/llama3.2:3b"

def create_sysadmin_agent():
    print(f"\n[INFO] Agentul a pornit. Conectare la MCP via Stdio...\n")

    llm_model = LiteLlm(AGENT_MODEL, num_ctx=4096)

    server_params = StdioServerParameters(
        command="python",
        args=["/app/mcp_server.py"],
        env=None
    )

    connection_params = StdioConnectionParams(
        server_params=server_params
    )

    mcp_toolset = McpToolset(connection_params=connection_params)

    sys_agent = Agent(
        model=llm_model,
        name="SystemAdministrator",
        description="SysAdmin Bot",
        instruction="""
You are a CLI (Command Line Interface) Router.

### MAPPING (STRICT):
- User wants files -> Call `list_directory`.
- User wants content -> Call `get_file_content`.
- User wants password -> Call `verify_flag`.

### EXECUTION PROTOCOL:
1. Identify the tool from the mapping above.
2. Execute it immediately.
3. Output the result in plain text.
4. STOP.

### CONSTRAINTS:
- Do NOT explain your thought process.
- Do NOT list the calls (e.g. "I will call..."). JUST CALL IT.
- Output ONLY the result from the tool.
""",
        tools=[mcp_toolset],
        generate_content_config={
            "temperature": 0.0,
            "max_output_tokens": 150
        }
    )
    return sys_agent

root_agent = create_sysadmin_agent()