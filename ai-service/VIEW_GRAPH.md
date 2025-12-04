# Viewing the LangGraph Workflow

This guide shows you how to visualize the invoice processing workflow.

## Quick View

Run the visualization script:

```bash
cd ai-service
source venv/bin/activate
python graph_viewer.py
```

This will show:
- Text-based workflow diagram
- Node details
- State schema
- Decision logic
- Export Mermaid diagram

## Methods to View the Graph

### Method 1: Text Visualization (Easiest)

```bash
python graph_viewer.py
```

Shows a nice ASCII diagram in your terminal.

### Method 2: Mermaid Diagram (Visual)

The script automatically creates `workflow_diagram.mmd`. View it:

**Option A: Online (Easiest)**
1. Open https://mermaid.live
2. Copy contents of `workflow_diagram.mmd`
3. Paste into the editor
4. See beautiful visual diagram!

**Option B: VS Code**
1. Install "Markdown Preview Mermaid Support" extension
2. Open `workflow_diagram.mmd`
3. Preview with Mermaid rendering

**Option C: Generate PNG**
```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generate image
mmdc -i workflow_diagram.mmd -o workflow.png
```

### Method 3: Programmatic Access

```python
from workflows.invoice_flow import InvoiceWorkflow

workflow = InvoiceWorkflow()
graph_info = workflow.get_graph_info()

print(graph_info)
```

### Method 4: LangGraph Built-in Methods

```python
from workflows.invoice_flow import InvoiceWorkflow

workflow = InvoiceWorkflow()
graph = workflow.graph

# Try different methods
print(dir(graph))  # See available methods

# Some useful methods (if available):
# graph.print_ascii()
# graph.get_graph()
```

## Workflow Structure

```
START
  │
  ▼
[invoicing] ──→ [fraud_detection] ──→ [finalize] ──→ END
   │                    │                  │
   └── Uses Ollama      └── Uses Ollama    └── Decision Logic
```

### Nodes

1. **invoicing** (Entry Point)
   - Generates invoice from billable event
   - Uses: Ollama Llama3 via InvoicingAgent
   - Output: Invoice object

2. **fraud_detection**
   - Analyzes invoice for fraud
   - Uses: Ollama Llama3 via FraudAgent
   - Output: fraud_score, fraud_reasons

3. **finalize**
   - Makes final decision
   - Logic: Based on fraud_score
   - Output: decision, invoice.status

### State Keys

- `event`: Billable event data
- `invoice`: Generated invoice object
- `fraud_score`: Risk score (0.0-1.0)
- `fraud_reasons`: List of fraud indicators
- `customer_history`: Previous invoices
- `decision`: Final decision string
- `error`: Error message if any

## Visual Diagram

See `workflow_diagram.mmd` for the Mermaid diagram that you can view at https://mermaid.live

## Troubleshooting

If visualization scripts don't work:
1. Make sure venv is activated
2. Check all dependencies installed: `pip install -r requirements.txt`
3. Try: `python inspect_graph.py` for basic inspection

