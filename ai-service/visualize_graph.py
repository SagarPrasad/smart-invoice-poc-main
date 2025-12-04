#!/usr/bin/env python3
"""
Visualize the LangGraph workflow structure.
Shows nodes, edges, and state schema.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from workflows.invoice_flow import InvoiceWorkflow, WorkflowState

def print_graph_structure():
    """Print the workflow graph structure."""
    print("=" * 60)
    print("Smart Invoice POC - LangGraph Workflow Visualization")
    print("=" * 60)
    print()
    
    # Initialize workflow
    workflow = InvoiceWorkflow()
    graph = workflow.graph
    
    # Get graph structure
    print("📊 WORKFLOW STRUCTURE")
    print("-" * 60)
    print()
    
    # Print nodes (we know the structure from the code)
    print("🔵 NODES:")
    nodes = ["invoicing", "fraud_detection", "finalize"]
    
    for i, node in enumerate(nodes, 1):
        node_descriptions = {
            "invoicing": "Generate invoice from billable event",
            "fraud_detection": "Analyze invoice for fraud indicators",
            "finalize": "Make final decision (approved/pending/flagged)"
        }
        print(f"  {i}. {node:20} → {node_descriptions.get(node, '')}")
    
    print()
    
    # Print edges
    print("➡️  EDGES (Flow):")
    edges = [
        ("START", "invoicing"),
        ("invoicing", "fraud_detection"),
        ("fraud_detection", "finalize"),
        ("finalize", "END")
    ]
    
    for i, (from_node, to_node) in enumerate(edges, 1):
        arrow = "→"
        if from_node == "START":
            print(f"  {i}. [{from_node:20}] {arrow} [{to_node}]")
        elif to_node == "END":
            print(f"  {i}. [{from_node:20}] {arrow} [{to_node:20}]")
        else:
            print(f"  {i}. [{from_node:20}] {arrow} [{to_node:20}]")
    
    print()
    
    # Print state schema
    print("📋 STATE SCHEMA:")
    print("-" * 60)
    state_fields = [
        ("event", "dict", "Billable event data"),
        ("invoice", "Invoice", "Generated invoice object"),
        ("fraud_score", "float", "Fraud risk score (0.0-1.0)"),
        ("fraud_reasons", "list", "List of fraud indicators"),
        ("customer_history", "list", "Previous invoices for customer"),
        ("decision", "str", "Final decision (approved/pending/flagged/rejected)"),
        ("error", "str", "Error message if any")
    ]
    
    for field, field_type, description in state_fields:
        print(f"  • {field:20} ({field_type:15}) - {description}")
    
    print()
    
    # Print workflow flow
    print("🔄 EXECUTION FLOW:")
    print("-" * 60)
    print("""
    1. [START]
       │
       ▼
    2. [invoicing] ───────────────────────────────┐
       │                                           │
       │ • Load event data                         │
       │ • Get customer history                    │
       │ • Call InvoicingAgent                     │
       │ • Generate invoice using Ollama Llama3    │
       │                                           │
       ▼                                           │
    3. [fraud_detection] ─────────────────────────┤
       │                                           │
       │ • Analyze invoice                         │
       │ • Call FraudAgent                         │
       │ • Calculate fraud_score                   │
       │ • Generate fraud_reasons                 │
       │                                           │
       ▼                                           │
    4. [finalize] ────────────────────────────────┤
       │                                           │
       │ • Evaluate fraud_score                   │
       │ • Set invoice status:                     │
       │   - fraud_score >= 0.7 → FLAGGED         │
       │   - fraud_score >= 0.4 → PENDING         │
       │   - fraud_score < 0.4  → APPROVED        │
       │ • Set decision value                      │
       │                                           │
       ▼                                           │
    5. [END]                                       │
       │                                           │
       └──────────────────────────────────────────┘
       Return: {invoice, fraud_score, fraud_reasons, decision}
    """)
    
    print()
    print("=" * 60)
    print("💡 TIP: Use LangGraph Studio or Mermaid for visual diagrams")
    print("=" * 60)

def export_mermaid_diagram():
    """Export workflow as Mermaid diagram."""
    mermaid = """
graph TD
    Start([START]) --> Invoicing[invoicing<br/>Generate Invoice]
    Invoicing --> FraudDetection[fraud_detection<br/>Analyze Fraud]
    FraudDetection --> Finalize[finalize<br/>Make Decision]
    Finalize --> End([END])
    
    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Invoicing fill:#87CEEB
    style FraudDetection fill:#FFA500
    style Finalize fill:#DDA0DD
    """
    
    output_file = Path(__file__).parent / "workflow_diagram.mmd"
    with open(output_file, "w") as f:
        f.write(mermaid.strip())
    
    print(f"\n✅ Mermaid diagram exported to: {output_file}")
    print("\nTo view:")
    print("  1. Copy content to https://mermaid.live")
    print("  2. Or use Mermaid extension in VS Code")
    print("  3. Or use: mmdc -i workflow_diagram.mmd -o workflow_diagram.png")

if __name__ == "__main__":
    try:
        print_graph_structure()
        print()
        export_mermaid_diagram()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

