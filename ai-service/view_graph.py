#!/usr/bin/env python3
"""
Interactive graph viewer using LangGraph's built-in visualization.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from workflows.invoice_flow import InvoiceWorkflow
    from langgraph.graph import StateGraph
    
    def show_graph_info():
        """Show graph information and structure."""
        print("=" * 70)
        print("LangGraph Workflow - Graph Structure")
        print("=" * 70)
        print()
        
        workflow = InvoiceWorkflow()
        graph = workflow.graph
        
        # Try to get graph structure
        try:
            # Get the compiled graph's internal structure
            if hasattr(graph, 'get_graph'):
                graph_dict = graph.get_graph()
                print("📊 Graph Dictionary Structure:")
                print("-" * 70)
                import json
                print(json.dumps(graph_dict, indent=2, default=str))
                print()
        except Exception as e:
            print(f"Note: Could not extract full graph structure: {e}")
            print()
        
        # Manual structure display
        print("🔵 NODES:")
        print("-" * 70)
        nodes_info = [
            ("invoicing", "Invoice Generation", "Generates invoice from billable event using Ollama"),
            ("fraud_detection", "Fraud Analysis", "Analyzes invoice for fraud indicators using Ollama"),
            ("finalize", "Decision Making", "Sets invoice status based on fraud score")
        ]
        
        for node_id, name, description in nodes_info:
            print(f"  • {node_id}")
            print(f"    Name: {name}")
            print(f"    Description: {description}")
            print()
        
        print("➡️  EDGES:")
        print("-" * 70)
        edges = [
            ("START", "invoicing", "Entry point"),
            ("invoicing", "fraud_detection", "After invoice generation"),
            ("fraud_detection", "finalize", "After fraud analysis"),
            ("finalize", "END", "Workflow complete")
        ]
        
        for from_node, to_node, description in edges:
            print(f"  {from_node:20} → {to_node:20}  ({description})")
        
        print()
        print("📋 STATE KEYS:")
        print("-" * 70)
        state_keys = [
            "event", "invoice", "fraud_score", "fraud_reasons",
            "customer_history", "decision", "error"
        ]
        for key in state_keys:
            print(f"  • {key}")
        
        print()
        print("=" * 70)
        print("💡 To visualize in LangGraph Studio:")
        print("   1. Install: pip install langgraph-studio")
        print("   2. Run: langgraph studio")
        print("   3. Load this workflow")
        print("=" * 70)
    
    if __name__ == "__main__":
        show_graph_info()

except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're in the ai-service directory and venv is activated")
    sys.exit(1)

