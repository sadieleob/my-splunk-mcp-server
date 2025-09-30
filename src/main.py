# src/main.py

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# This is a crucial step to ensure Python can find your 'core' and 'tools' modules
# when you run this script from the project root.
# It adds the 'src' directory to the Python path.
sys.path.append(str(Path(__file__).parent.resolve()))

from core.server import DynamicMCPServer


def main():
    """Configures and runs the MCP server."""
    # Load .env file from the project root (one level up from src)
    project_root = Path(__file__).parent.parent
    load_dotenv(dotenv_path=project_root / ".env")

    # 1. Configure logging
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(level=log_level, format='%(asctime)s - %(levelname)s - %(message)s')

    # 2. Get server configuration from environment variables
    server_name = os.getenv("SERVER_NAME", "Splunk MCP Server")
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8050))
    transport = os.getenv("TRANSPORT", "sse")

    # 3. Define the path to the tools directory
    tools_directory = project_root / "src" / "tools"

    # 4. Initialize, load tools, and run the server
    server = DynamicMCPServer(name=server_name, tools_dir=str(tools_directory))
    server.load_tools()
    server.run(transport=transport, host=host, port=port)


if __name__ == "__main__":
    main()