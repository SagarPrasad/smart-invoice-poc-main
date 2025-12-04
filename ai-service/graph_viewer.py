#!/usr/bin/env python3
"""
View LangGraph workflow structure and export visualizations.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from workflows.invoice_flow import InvoiceWorkflow, WorkflowState

def print_text_diagram():
    """Print a text-based diagram of the workflow."""
    print("""
╔════════════════════════════════════════════════════════════════╗
║           Smart Invoice POC - LangGraph Workflow               ║
╚════════════════════════════════════════════════════════════════╝

┌────────────────────────────────────────────────────────────────┐
│                        WORKFLOW FLOW                            │
└────────────────────────────────────────────────────────────────┘

    [START]
      │
      ▼
┌─────────────────┐
│   invoicing     │  Node 1: Generate Invoice
│                 │  • Loads billable event
│  Uses:          │  • Gets customer history
│  Ollama Llama3  │  • Calls InvoicingAgent
│                 │  • Generates invoice JSON
└────────┬────────┘
         │
         │ State: {invoice: Invoice}
         │
         ▼
┌─────────────────┐
│ fraud_detection │  Node 2: Analyze Fraud
│                 │  • Analyzes invoice
│  Uses:          │  • Calls FraudAgent
│  Ollama Llama3  │  • Calculates fraud_score
│                 │  • Generates fraud_reasons
└────────┬────────┘
         │
         │ State: {fraud_score: float, fraud_reasons: list}
         │
         ▼
┌─────────────────┐
│    finalize     │  Node 3: Make Decision
│                 │  • Evaluates fraud_score
│  Logic:         │  • Sets invoice.status:
│  Score-based    │    - >= 0.7 → FLAGGED
│                 │    - >= 0.4 → PENDING
│                 │    - < 0.4  → APPROVED
└────────┬────────┘
         │
         │ State: {decision: str, invoice.status: InvoiceStatus}
         │
         ▼
      [END]

┌────────────────────────────────────────────────────────────────┐
│                        STATE SCHEMA                             │
└────────────────────────────────────────────────────────────────┘

WorkflowState {
    event: dict              # Billable event data
    invoice: Invoice        # Generated invoice object
    fraud_score: float      # Risk score (0.0-1.0)
    fraud_reasons: list     # List of fraud indicators
    customer_history: list   # Previous invoices for customer
    decision: str           # Final decision (approved/pending/flagged/rejected)
    error: str              # Error message if any
}

┌────────────────────────────────────────────────────────────────┐
│                      NODE DETAILS                               │
└────────────────────────────────────────────────────────────────┘

1. invoicing (Entry Point)
   ├─ Input: event, customer_history
   ├─ Process: Generate invoice using Ollama
   ├─ Output: invoice object
   └─ Error Handling: Sets error state on failure

2. fraud_detection
   ├─ Input: invoice, customer_history
   ├─ Process: Analyze for fraud using Ollama
   ├─ Output: fraud_score, fraud_reasons
   └─ Error Handling: Sets error state on failure

3. finalize
   ├─ Input: invoice, fraud_score
   ├─ Process: Decision logic based on score
   ├─ Output: decision, invoice.status
   └─ Error Handling: Sets decision="error" on failure

┌────────────────────────────────────────────────────────────────┐
│                    DECISION LOGIC                               │
└────────────────────────────────────────────────────────────────┘

fraud_score >= 0.7  →  status: FLAGGED    decision: "flagged"
fraud_score >= 0.4  →  status: PENDING    decision: "review"
fraud_score < 0.4   →  status: APPROVED   decision: "approved"
error exists        →  status: REJECTED   decision: "error"
""")

def export_graph_info():
    """Export graph information to files."""
    base_dir = Path(__file__).parent
    
    # Mermaid diagram
    mermaid_content = """graph TD
    Start([START]) --> Invoicing[invoicing<br/>Generate Invoice<br/>from Event]
    Invoicing --> FraudDetection[fraud_detection<br/>Analyze Fraud<br/>Risk Score]
    FraudDetection --> Finalize[finalize<br/>Make Decision<br/>Set Status]
    Finalize --> End([END])
    
    Invoicing -.->|Uses| Ollama1[Ollama Llama3<br/>Invoice Generation]
    FraudDetection -.->|Uses| Ollama2[Ollama Llama3<br/>Fraud Analysis]
    
    style Start fill:#90EE90,stroke:#333,stroke-width:2px
    style End fill:#FFB6C1,stroke:#333,stroke-width:2px
    style Invoicing fill:#87CEEB,stroke:#333,stroke-width:2px
    style FraudDetection fill:#FFA500,stroke:#333,stroke-width:2px
    style Finalize fill:#DDA0DD,stroke:#333,stroke-width:2px
    style Ollama1 fill:#E6E6FA,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    style Ollama2 fill:#E6E6FA,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
"""
    
    mermaid_file = base_dir / "workflow_diagram.mmd"
    with open(mermaid_file, "w") as f:
        f.write(mermaid_content)
    
    print(f"\n✅ Mermaid diagram saved to: {mermaid_file}")
    print("\n📝 To view the diagram:")
    print("   1. Online: Copy content to https://mermaid.live")
    print("   2. VS Code: Install 'Markdown Preview Mermaid Support' extension")
    print("   3. CLI: Install mermaid-cli and run: mmdc -i workflow_diagram.mmd -o workflow.png")

if __name__ == "__main__":
    print_text_diagram()
    export_graph_info()
    print("\n" + "=" * 64)
    print("💡 TIP: Use LangGraph's get_graph() method for programmatic access")
    print("=" * 64)

