# Invoice Processing Workflow Diagram

This document contains a visual representation of the LangGraph workflow.

## Workflow Graph

```mermaid
graph TD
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
```

## Workflow Description

### Node 1: invoicing
- **Purpose**: Generate invoice from billable event
- **Technology**: Ollama Llama3 via InvoicingAgent
- **Input**: Billable event data, customer history
- **Output**: Invoice object with line items, totals, dates

### Node 2: fraud_detection
- **Purpose**: Analyze invoice for fraud indicators
- **Technology**: Ollama Llama3 via FraudAgent
- **Input**: Generated invoice, customer history
- **Output**: Fraud score (0.0-1.0) and list of fraud reasons

### Node 3: finalize
- **Purpose**: Make final decision based on fraud analysis
- **Logic**: 
  - fraud_score >= 0.7 → Status: FLAGGED
  - fraud_score >= 0.4 → Status: PENDING
  - fraud_score < 0.4 → Status: APPROVED
- **Output**: Final decision and invoice status

## State Flow

The workflow maintains state through these keys:
- `event`: Original billable event
- `invoice`: Generated invoice object
- `fraud_score`: Risk score from fraud analysis
- `fraud_reasons`: List of detected fraud indicators
- `customer_history`: Previous invoices for context
- `decision`: Final decision string
- `error`: Error message if processing fails

## How to View This Diagram

### Option 1: VS Code / Cursor (Recommended)
1. Install the **"Markdown Preview Mermaid Support"** extension
2. Open this file (`WORKFLOW_DIAGRAM.md`)
3. Press `Cmd+Shift+V` (Mac) or `Ctrl+Shift+V` (Windows/Linux) to preview
4. The Mermaid diagram will render in the preview!

### Option 2: Online Viewer
1. Copy the Mermaid code block (between ```mermaid and ```)
2. Go to https://mermaid.live
3. Paste and view the diagram

### Option 3: GitHub/GitLab
If you push this to GitHub or GitLab, the diagram will automatically render in the markdown file.

## Installing the Extension

### In VS Code / Cursor:
1. Open Extensions view: `Cmd+Shift+X` (Mac) or `Ctrl+Shift+X` (Windows/Linux)
2. Search for: **"Markdown Preview Mermaid Support"**
3. Install the extension by **Matt Bierner** (or similar)
4. Reload the window if prompted
5. Open this file and preview it!

### Alternative Extensions:
- **"Mermaid Preview"** by vstirbu
- **"Markdown Preview Enhanced"** by Yiyi Wang (includes Mermaid support)

## Legend

- **Solid arrows** (→): Data flow between nodes
- **Dashed arrows** (-.->): External dependencies (Ollama)
- **Green node**: Start point
- **Pink node**: End point
- **Blue node**: Invoice generation
- **Orange node**: Fraud detection
- **Purple node**: Decision making
- **Lavender nodes**: External services (Ollama)

