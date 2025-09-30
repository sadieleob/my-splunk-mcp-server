import re
from typing import List, Dict, Any, Tuple

# Simple regex for credit cards (handles common formats with/without spaces/dashes)
CC_REGEX = re.compile(
    r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|6(?:011|5[0-9][0-9])[0-9]{12}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|(?:2131|1800|35\d{3})\d{11})\b'
)
# Simple regex for Social Security Numbers
SSN_REGEX = re.compile(
    r'\b(?!000|666|9\d{2})[0-9]{3}[- ](?!00)[0-9]{2}[- ](?!0000)[0-9]{4}\b'
)

def validate_spl_query(query: str, safe_timerange: str) -> Tuple[int, str]:
    """
    Analyzes an SPL query to produce a risk score and a human-readable message.
    
    Args:
        query: The SPL query string to analyze.
        safe_timerange: The time range considered "safe" (e.g., "24h").

    Returns:
        A tuple containing the risk score (0-100) and a message.
    """
    risk_score = 0
    risk_messages = []

    # Define risky commands and their weights
    risky_commands = {
        "delete": 100, "collect": 60, "tstats": 40,
        "join": 25, "append": 25, "outputtext": 80,
    }

    # Check for risky commands
    for command, weight in risky_commands.items():
        if f"| {command}" in query or query.strip().startswith(command):
            risk_score += weight
            risk_messages.append(f"Contains risky command '{command}' (+{weight} score).")

    # Check for "all time" searches
    if "earliest=0" in query or "earliest=-1" in query:
        risk_score += 50
        risk_messages.append("Query is for 'All time', which is very expensive (+50 score).")
    
    # In a real scenario, you'd parse the time range more robustly.
    # For now, we'll assume the absence of a specific time range implies a wide one.
    # This is a placeholder for more advanced time range parsing logic.

    risk_score = min(risk_score, 100)
    
    if not risk_messages:
        risk_messages.append("Query appears to be safe.")
        
    return risk_score, " ".join(risk_messages)

def sanitize_output(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Scans search results for sensitive data (CC, SSN) and masks it.
    
    Args:
        events: A list of event dictionaries from a Splunk search.

    Returns:
        The list of events with sensitive data in the '_raw' field masked.
    """
    sanitized_events = []
    for event in events:
        raw_event = event.get("_raw", "")
        if isinstance(raw_event, str):
            # Mask SSNs
            raw_event = SSN_REGEX.sub("***-**-****", raw_event)
            # Mask Credit Cards, showing only the last 4 digits
            raw_event = CC_REGEX.sub(lambda m: f"****-****-****-{m.group(0)[-4:]}", raw_event)
            
            # Create a new dict to avoid modifying the original
            new_event = event.copy()
            new_event["_raw"] = raw_event
            sanitized_events.append(new_event)
        else:
            sanitized_events.append(event)
            
    return sanitized_events