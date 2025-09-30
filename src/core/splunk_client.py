import asyncio
from typing import Any, Dict, List

import splunklib.client as client
import splunklib.results as results


class SplunkAPIError(Exception):
    """Custom exception for Splunk API errors."""
    def __init__(self, message, details=None):
        super().__init__(message)
        self.details = details


class SplunkClient:
    """An asynchronous client for interacting with the Splunk API."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.service: client.Service = None

    async def connect(self):
        """Connects to the Splunk service."""
        def sync_connect():
            try:
                # Use token if available, otherwise username/password
                if self.config.get("splunk_token"):
                    return client.connect(
                        host=self.config.get("splunk_host"),
                        port=self.config.get("splunk_port"),
                        token=self.config.get("splunk_token"),
                        verify=self.config.get("verify_ssl", False)
                    )
                else:
                    return client.connect(
                        host=self.config.get("splunk_host"),
                        port=self.config.get("splunk_port"),
                        username=self.config.get("splunk_username"),
                        password=self.config.get("splunk_password"),
                        verify=self.config.get("verify_ssl", False)
                    )
            except Exception as e:
                raise SplunkAPIError(f"Splunk connection failed: {e}")

        # The splunk-sdk is synchronous, so we run it in a thread to avoid blocking
        self.service = await asyncio.to_thread(sync_connect)

    async def disconnect(self):
        """Disconnects from the Splunk service."""
        if self.service:
            # The SDK doesn't have a persistent connection, but we can clear the service object
            self.service = None

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect()

    async def search_oneshot(self, query: str, earliest_time: str, latest_time: str, max_count: int) -> List[Dict]:
        """Performs a oneshot (blocking) search."""
        if not self.service:
            raise SplunkAPIError("Client not connected.")

        def sync_search():
            try:
                kwargs_oneshot = {
                    "earliest_time": earliest_time,
                    "latest_time": latest_time,
                    "count": max_count
                }
                search_query = f"search {query}"
                reader = results.ResultsReader(self.service.jobs.oneshot(search_query, **kwargs_oneshot))
                return [dict(result) for result in reader]
            except Exception as e:
                raise SplunkAPIError(f"Oneshot search failed", details=str(e))

        return await asyncio.to_thread(sync_search)

    async def get_indexes(self) -> List[Dict]:
        """Retrieves a list of Splunk indexes."""
        if not self.service:
            raise SplunkAPIError("Client not connected.")

        def sync_get_indexes():
            try:
                return [dict(index.content) for index in self.service.indexes]
            except Exception as e:
                raise SplunkAPIError("Failed to get indexes", details=str(e))

        return await asyncio.to_thread(sync_get_indexes)

    async def get_saved_searches(self) -> List[Dict]:
        """Retrieves a list of saved searches."""
        if not self.service:
            raise SplunkAPIError("Client not connected.")
        
        def sync_get_saved_searches():
            try:
                return [dict(search.content) for search in self.service.saved_searches]
            except Exception as e:
                raise SplunkAPIError("Failed to get saved searches", details=str(e))
        
        return await asyncio.to_thread(sync_get_saved_searches)