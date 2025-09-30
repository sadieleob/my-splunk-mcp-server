import importlib.util
import logging
import sys
from pathlib import Path

from fastmcp import FastMCP
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

# This global instance is what tools will import. It will be replaced.
mcp: FastMCP = FastMCP(name="Default Server")


class DynamicMCPServer:
    """A reusable MCP server with dynamic tool loading capabilities."""

    def __init__(self, name: str, tools_dir: str):
        global mcp
        self.name = name
        self.tools_dir = Path(tools_dir)

        # Define the CORS middleware. This tells the server to accept
        # cross-origin requests from the MCP Inspector.
        middleware = [
            Middleware(
                CORSMiddleware,
                allow_origins=["*"],
                allow_credentials=True,
                allow_methods=["*"],
                allow_headers=["*"],
            )
        ]

        # Initialize the FastMCP instance, passing the middleware directly.
        # This is the intended way to add CORS support.
        mcp = FastMCP(name=self.name, middleware=middleware)
        self.mcp = mcp
        
        self.loaded_tools: list[str] = []
        logging.info(f"Initialized MCP Server: '{self.name}' with CORS middleware.")

    def load_tools(self) -> None:
        """Discovers and loads all tools from the specified tools directory."""
        if not self.tools_dir.is_dir():
            logging.error(f"Tools directory '{self.tools_dir}' not found. Exiting.")
            sys.exit(1)

        tool_files = [f for f in self.tools_dir.glob("*.py") if f.name != "__init__.py"]
        if not tool_files:
            logging.warning(f"No Python tool files found in {self.tools_dir}.")
            return

        for tool_file in tool_files:
            tool_name = tool_file.stem
            try:
                spec = importlib.util.spec_from_file_location(tool_name, tool_file)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    sys.path.insert(0, str(self.tools_dir.parent))
                    spec.loader.exec_module(module)
                    sys.path.pop(0)
                    self.loaded_tools.append(tool_name)
                    logging.debug(f"Successfully loaded tool module: {tool_name}")
                else:
                    raise ImportError("Could not create module spec.")
            except Exception:
                logging.exception(f"Failed to load tool '{tool_name}' from {tool_file}.")
                sys.exit(1)

        logging.info(f"📦 Successfully loaded {len(self.loaded_tools)} tools: {self.loaded_tools}")

    def run(self, transport: str, host: str, port: int) -> None:
        """Starts the server using FastMCP's built-in runner."""
        transport = transport.lower()
        logging.info(f"Starting server in '{transport}' mode...")

        if transport in ["sse", "http"]:
            logging.info(f"Listening on http://{host}:{port}/mcp")
            # Use the built-in run method
            self.mcp.run(transport=transport, host=host, port=port, path="/mcp")
        else:
            logging.error(f"Unsupported transport '{transport}'.")
            sys.exit(1)