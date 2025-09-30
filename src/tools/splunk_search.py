# src/tools/splunk_search.py

import os
import sys
from typing import List

# This import works because of the path modifications in server.py
from core.server import mcp

try:
    import splunklib.client as client
    import splunklib.results as results
except ImportError:
    print("Splunk SDK not found. Please run 'pip install splunk-sdk'", file=sys.stderr)
    sys.exit(1)


@mcp.tool()
def search_splunk(query: str, earliest_time: str = "-24h", latest_time: str = "now") -> List[dict]:
    """
    Runs a search query against Splunk and returns the results.
    The query must be a non-transforming search (e.g., not using stats, chart, timechart).
    Example: 'index=_internal | head 10'
    """
    # Read configuration from environment variables
    splunk_host = os.getenv("SPLUNK_HOST")
    splunk_port = int(os.getenv("SPLUNK_PORT", 8089))
    splunk_user = os.getenv("SPLUNK_USERNAME")
    splunk_pass = os.getenv("SPLUNK_PASSWORD")
    splunk_token = os.getenv("SPLUNK_TOKEN")
    verify_ssl = os.getenv("VERIFY_SSL", "false").lower() == "true"

    try:
        # Connect to Splunk using token if available, otherwise user/pass
        if splunk_token:
            service = client.connect(
                host=splunk_host,
                port=splunk_port,
                token=splunk_token,
                verify=verify_ssl
            )
        else:
            service = client.connect(
                host=splunk_host,
                port=splunk_port,
                username=splunk_user,
                password=splunk_pass,
                verify=verify_ssl
            )

        # Set search parameters
        search_kwargs = {"earliest_time": earliest_time, "latest_time": latest_time}
        
        # Execute the search
        job = service.jobs.create(f"search {query}", **search_kwargs)

        # Wait for the job to finish
        while not job.is_done():
            pass

        # Get results
        search_results = []
        reader = results.ResultsReader(job.results())
        for result in reader:
            if isinstance(result, dict):
                search_results.append(result)

        return search_results

    except Exception as e:
        return [{"error": f"An error occurred: {str(e)}"}]