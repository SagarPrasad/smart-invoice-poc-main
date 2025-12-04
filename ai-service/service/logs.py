import json
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)


def log_event(event_type: str, data: Dict[str, Any], level: str = "INFO", correlation_id: str = None):
    """
    Simple JSON logging service for the POC.
    
    Args:
        event_type: Type of event (e.g., "invoice_created", "fraud_detected")
        data: Event data dictionary
        level: Log level (INFO, WARNING, ERROR)
        correlation_id: Optional correlation ID to track related events
    """
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": level,
        "event_type": event_type,
        "correlation_id": correlation_id,
        "data": data
    }
    
    log_file = LOG_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry) + "\n")


def get_logs(date: str = None) -> list:
    """
    Retrieve logs for a specific date.
    
    Args:
        date: Date in YYYY-MM-DD format. If None, uses today.
    
    Returns:
        List of log entries
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    log_file = LOG_DIR / f"{date}.jsonl"
    
    if not log_file.exists():
        return []
    
    logs = []
    with open(log_file, "r") as f:
        for line in f:
            if line.strip():
                logs.append(json.loads(line))
    
    return logs


def get_invoice_trace(invoice_id: str = None, invoice_number: str = None) -> List[Dict[str, Any]]:
    """
    Get audit trail/timeline for a specific invoice.
    Returns all events related to the invoice in chronological order.
    
    Args:
        invoice_id: Invoice ID to trace
        invoice_number: Invoice number to trace (alternative to invoice_id)
    
    Returns:
        List of trace events in chronological order
    """
    if not invoice_id and not invoice_number:
        return []
    
    # Get logs from today and yesterday (in case invoice was created yesterday)
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    all_logs = []
    for date in [today, yesterday]:
        logs = get_logs(date)
        all_logs.extend(logs)
    
    # Filter logs related to this invoice
    trace_events = []
    for log_entry in all_logs:
        data = log_entry.get("data", {})
        
        # Check if this log entry is related to the invoice
        is_related = False
        if invoice_id and (data.get("invoice_id") == invoice_id or data.get("id") == invoice_id):
            is_related = True
        if invoice_number and data.get("invoice_number") == invoice_number:
            is_related = True
        
        if is_related:
            trace_events.append(log_entry)
    
    # Sort by timestamp
    trace_events.sort(key=lambda x: x.get("timestamp", ""))
    
    return trace_events


def create_trace_entry(
    agent_name: str,
    action: str,
    invoice_id: str = None,
    invoice_number: str = None,
    status: str = None,
    details: Dict[str, Any] = None,
    correlation_id: str = None
) -> Dict[str, Any]:
    """
    Create a structured trace entry for agent actions.
    
    Args:
        agent_name: Name of the agent (e.g., "InvoicingAgent", "FraudAgent")
        action: Action performed (e.g., "generate_invoice", "analyze_fraud")
        invoice_id: Invoice ID
        invoice_number: Invoice number
        status: Status/result of the action
        details: Additional details
        correlation_id: Correlation ID for tracking
    
    Returns:
        Trace entry dictionary
    """
    return {
        "timestamp": datetime.now().isoformat(),
        "agent": agent_name,
        "action": action,
        "invoice_id": invoice_id,
        "invoice_number": invoice_number,
        "status": status,
        "details": details or {}
    }

