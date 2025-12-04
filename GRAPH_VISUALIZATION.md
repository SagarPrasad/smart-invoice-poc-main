# Graph Visualization Guide

## Quick Start

### View in Terminal
```bash
cd ai-service
source venv/bin/activate
python graph_viewer.py
```

### View Online (Visual Diagram)
1. Open https://mermaid.live
2. Copy contents from `ai-service/workflow_diagram.mmd`
3. Paste and see the visual graph!

### View via API
```bash
curl http://localhost:8000/api/workflow/graph | jq
```

## Workflow Structure

```
┌─────────────────────────────────────────────────────────┐
│              Invoice Processing Workflow                 │
└─────────────────────────────────────────────────────────┘

    [START]
      │
      ▼
┌──────────────┐
│  invoicing   │  ← Node 1: Generate Invoice
│              │     Uses: Ollama Llama3
└──────┬───────┘
       │
       ▼
┌──────────────┐
│fraud_detection│ ← Node 2: Analyze Fraud
│              │     Uses: Ollama Llama3
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   finalize   │  ← Node 3: Make Decision
│              │     Logic: Score-based
└──────┬───────┘
       │
       ▼
     [END]
```

## Available Tools

### 1. `graph_viewer.py` - Best for Overview
Shows beautiful ASCII diagram with full details.

### 2. `visualize_graph.py` - Detailed Structure
Shows nodes, edges, state schema, and execution flow.

### 3. `inspect_graph.py` - Technical Details
Shows graph object methods and technical information.

### 4. API Endpoint - Programmatic Access
```bash
curl http://localhost:8000/api/workflow/graph
```

## Mermaid Diagram

The workflow is exported as a Mermaid diagram in `workflow_diagram.mmd`.

**View it at**: https://mermaid.live

Just copy the file contents and paste into the editor!

## Node Details

### Node 1: invoicing
- **Purpose**: Generate invoice from billable event
- **Input**: event, customer_history
- **Process**: Calls InvoicingAgent → Ollama Llama3
- **Output**: Invoice object
- **Error Handling**: Sets error state on failure

### Node 2: fraud_detection
- **Purpose**: Analyze invoice for fraud
- **Input**: invoice, customer_history
- **Process**: Calls FraudAgent → Ollama Llama3
- **Output**: fraud_score, fraud_reasons
- **Error Handling**: Sets error state on failure

### Node 3: finalize
- **Purpose**: Make final decision
- **Input**: invoice, fraud_score
- **Process**: Decision logic based on score
- **Output**: decision, invoice.status
- **Decision Rules**:
  - fraud_score >= 0.7 → FLAGGED
  - fraud_score >= 0.4 → PENDING
  - fraud_score < 0.4 → APPROVED

## State Flow

```
Initial State:
{
  event: {...},
  invoice: None,
  fraud_score: 0.0,
  fraud_reasons: [],
  customer_history: [...],
  decision: "pending",
  error: None
}

After invoicing:
{
  ...,
  invoice: Invoice(...),
  ...
}

After fraud_detection:
{
  ...,
  fraud_score: 0.85,
  fraud_reasons: ["High amount", ...],
  ...
}

After finalize:
{
  ...,
  decision: "flagged",
  invoice.status: InvoiceStatus.FLAGGED,
  ...
}
```

## Visual Representation

See the Mermaid diagram at:
- File: `ai-service/workflow_diagram.mmd`
- Online: https://mermaid.live (paste the file contents)

The diagram shows:
- Node flow (START → invoicing → fraud_detection → finalize → END)
- Ollama dependencies (dashed lines)
- Color-coded nodes

## Command Reference

```bash
# View text diagram
python graph_viewer.py

# View detailed structure
python visualize_graph.py

# Inspect graph object
python inspect_graph.py

# Get via API
curl http://localhost:8000/api/workflow/graph | jq

# View Mermaid diagram online
# 1. Open https://mermaid.live
# 2. Copy workflow_diagram.mmd contents
# 3. Paste and view
```

