import csv
import io
from collections import Counter
from typing import Any, Dict, List

def format_events_as_markdown(events: List[Dict[str, Any]], query: str) -> str:
    """Formats a list of Splunk events into a Markdown table."""
    if not events:
        return f"**Query:** `{query}`\n\nNo results found."

    # Determine headers from the keys of the first event
    headers = list(events[0].keys())
    
    # Build the Markdown table
    markdown = f"**Query:** `{query}`\n\n"
    markdown += f"| {' | '.join(headers)} |\n"
    markdown += f"|{'|'.join(['---'] * len(headers))}|\n"

    for event in events:
        row = [str(event.get(h, '')) for h in headers]
        markdown += f"| {' | '.join(row)} |\n"
        
    return markdown

def format_events_as_csv(events: List[Dict[str, Any]], query: str) -> str:
    """Formats a list of Splunk events into a CSV string."""
    if not events:
        return "" # Return empty string for no results

    # Use an in-memory text stream
    output = io.StringIO()
    
    # Get headers from the first event
    headers = list(events[0].keys())
    
    writer = csv.DictWriter(output, fieldnames=headers)
    writer.writeheader()
    writer.writerows(events)
    
    return output.getvalue()

def format_events_as_summary(events: List[Dict[str, Any]], query: str, count: int) -> str:
    """Creates a human-readable summary of the search results."""
    if not events:
        return f"Splunk Search Summary\nQuery: {query}\n\nFound 0 events."

    summary = f"Splunk Search Summary\nQuery: `{query}`\n\n"
    summary += f"Found {count} events.\n\n"

    # Get top sources, sourcetypes, and hosts
    sources = Counter(event.get('source') for event in events if 'source' in event)
    sourcetypes = Counter(event.get('sourcetype') for event in events if 'sourcetype' in event)
    hosts = Counter(event.get('host') for event in events if 'host' in event)

    if hosts:
        summary += "--- Top 5 Hosts ---\n"
        for host, num in hosts.most_common(5):
            summary += f"- {host}: {num} events\n"
        summary += "\n"

    if sourcetypes:
        summary += "--- Top 5 Sourcetypes ---\n"
        for sourcetype, num in sourcetypes.most_common(5):
            summary += f"- {sourcetype}: {num} events\n"
        summary += "\n"

    # Show a few raw events
    summary += "--- Sample Events ---\n"
    for i, event in enumerate(events[:3]): # Show up to 3 sample events
        summary += f"Event {i+1}:\n"
        summary += f"> {event.get('_raw', 'No raw event text.')}\n\n"

    return summary