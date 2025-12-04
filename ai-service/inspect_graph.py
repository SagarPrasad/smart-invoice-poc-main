#!/usr/bin/env python3
"""
Inspect LangGraph workflow using built-in methods.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from workflows.invoice_flow import InvoiceWorkflow

def inspect_graph():
    """Inspect the compiled graph structure."""
    workflow = InvoiceWorkflow()
    graph = workflow.graph
    
    print("=" * 70)
    print("LangGraph Workflow Inspection")
    print("=" * 70)
    print()
    
    # Try different methods to get graph info
    print("📊 Graph Object Type:", type(graph).__name__)
    print()
    
    # Check available methods
    print("🔍 Available Methods:")
    methods = [m for m in dir(graph) if not m.startswith('_')]
    for method in sorted(methods):
        print(f"  • {method}")
    print()
    
    # Try to get graph structure
    print("📋 Graph Structure:")
    print("-" * 70)
    
    # Known structure from code
    print("Nodes:")
    print("  1. invoicing")
    print("     - Function: _invoicing_node")
    print("     - Purpose: Generate invoice from event")
    print()
    print("  2. fraud_detection")
    print("     - Function: _fraud_detection_node")
    print("     - Purpose: Analyze invoice for fraud")
    print()
    print("  3. finalize")
    print("     - Function: _decision_node")
    print("     - Purpose: Make final decision")
    print()
    
    print("Edges:")
    print("  START → invoicing")
    print("  invoicing → fraud_detection")
    print("  fraud_detection → finalize")
    print("  finalize → END")
    print()
    
    # Try to print graph if method exists
    if hasattr(graph, 'print_ascii'):
        print("ASCII Representation:")
        print("-" * 70)
        try:
            graph.print_ascii()
        except Exception as e:
            print(f"  Could not print ASCII: {e}")
        print()
    
    # Try to get JSON representation
    if hasattr(graph, 'get_graph'):
        print("Graph Dictionary:")
        print("-" * 70)
        try:
            graph_dict = graph.get_graph()
            import json
            print(json.dumps(graph_dict, indent=2, default=str))
        except Exception as e:
            print(f"  Could not get graph dict: {e}")
        print()
    
    print("=" * 70)
    print("💡 To visualize:")
    print("   • Run: python graph_viewer.py")
    print("   • View: workflow_diagram.mmd in Mermaid Live Editor")
    print("   • Or use LangGraph Studio (if available)")
    print("=" * 70)

if __name__ == "__main__":
    inspect_graph()

