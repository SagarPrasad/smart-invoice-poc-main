# Smart Invoice POC - Architecture Document

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Technology Stack](#technology-stack)
4. [Component Architecture](#component-architecture)
5. [Data Flow](#data-flow)
6. [Sequence Flow Diagrams](#sequence-flow-diagrams)
7. [Use Cases](#use-cases)
8. [API Reference](#api-reference)
9. [Test Cases](#test-cases)
10. [Deployment Architecture](#deployment-architecture)
11. [Performance Considerations](#performance-considerations)
12. [Security Considerations](#security-considerations)
13. [Monitoring and Logging](#monitoring-and-logging)
14. [Troubleshooting Guide](#troubleshooting-guide)
15. [Future Enhancements](#future-enhancements)
16. [Dashboard Statistics Verification Checklist](#dashboard-statistics-verification-checklist)
17. [API Response Verification Checklist](#api-response-verification-checklist)
18. [Appendix](#appendix)

---

## System Overview

The Smart Invoice POC is an AI-powered invoice generation and fraud detection system that:
- Generates invoices from billable events using AI agents
- Detects fraud indicators using LLM-assisted analysis with rule-based decision thresholds
- Orchestrates multi-step workflows with LangGraph
- Provides a modern web dashboard for invoice management

### Key Features
- **AI-Powered Invoice Generation**: Uses Ollama Llama3 to generate professional invoices
- **Fraud Detection**: Analyzes invoices for suspicious patterns using LLM-assisted analysis and assigns risk scores based on rule-based thresholds
- **Workflow Orchestration**: LangGraph-based 3-node workflow for processing
- **Real-time Dashboard**: Next.js frontend with live invoice status updates
- **Pending Review & Approval**: Manager review workflow for pending invoices (approve/deny)
- **Invoice Escalation**: Manual escalation for review with timestamp tracking
- **Audit Trail & Governance**: Complete traceability of all agent actions and events

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Dashboard  │  │   Flagged    │  │   Detail     │         │
│  │    Page      │  │   Invoices   │  │    Page     │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                  │                  │                  │
│         └──────────────────┼──────────────────┘                  │
│                            │                                     │
│                   ┌────────▼─────────┐                           │
│                   │  API Routes      │                           │
│                   │  /api/process-   │                           │
│                   │  invoices        │                           │
│                   └────────┬─────────┘                           │
└────────────────────────────┼─────────────────────────────────────┘
                             │ HTTP
┌────────────────────────────▼─────────────────────────────────────┐
│                      Backend API Layer                            │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │              FastAPI Application (main.py)              │    │
│  │  • POST /process                                         │    │
│  │  • GET /api/invoices                                    │    │
│  │  • GET /api/invoices/{id}                              │    │
│  │  • GET /api/invoices/flagged/list                      │    │
│  │  • GET /api/invoices/pending/list                      │    │
│  │  • GET /api/invoices/escalated/list                   │    │
│  │  • GET /api/invoices/{id}/trace                       │    │
│  │  • POST /api/invoices/{id}/approve                     │    │
│  │  • POST /api/invoices/{id}/deny                        │    │
│  │  • POST /api/invoices/{id}/escalate                    │    │
│  │  • GET /api/events                                     │    │
│  │  • GET /api/workflow/graph                            │    │
│  └───────────────────┬────────────────────────────────────┘    │
│                       │                                           │
│         ┌─────────────▼─────────────┐                            │
│         │   InvoiceWorkflow         │                            │
│         │   (LangGraph Orchestrator)│                            │
│         └─────────────┬─────────────┘                            │
│                       │                                           │
│    ┌──────────────────┼──────────────────┐                       │
│    │                  │                  │                       │
│ ┌──▼──────┐    ┌──────▼──────┐   ┌──────▼──────┐              │
│ │ Node 1: │───▶│ Node 2:      │──▶│ Node 3:     │              │
│ │Invoicing│    │Fraud         │   │Decision     │              │
│ │ Agent   │    │Detection     │   │Node         │              │
│ └────┬────┘    └──────┬───────┘   └──────┬──────┘              │
│      │                │                   │                      │
│      │                │                   │                      │
│ ┌────▼────────┐  ┌────▼────────┐                                │
│ │Invoicing    │  │Fraud        │                                │
│ │Agent        │  │Agent        │                                │
│ │(Ollama LLM) │  │(Ollama LLM) │                                │
│ └────┬────────┘  └────┬────────┘                                │
│      │                │                                           │
│      └────────┬───────┘                                           │
│               │                                                    │
│      ┌────────▼────────┐                                         │
│      │   Ollama        │                                         │
│      │   (Llama3)      │                                         │
│      └─────────────────┘                                         │
│                                                                   │
│  ┌──────────────────────────────────────────┐                  │
│  │         Data Layer                        │                  │
│  │  • /data/invoices.json                    │                  │
│  │  • /data/events.json                      │                  │
│  │  • /logs/*.jsonl                          │                  │
│  └──────────────────────────────────────────┘                  │
└───────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS framework
- **React Hooks** - State management

### Backend
- **FastAPI** - Modern Python web framework
- **LangGraph** - Workflow orchestration
- **LangChain** - LLM integration framework
- **Ollama** - Local LLM runtime (Llama3 model)
- **Pydantic** - Data validation and serialization
- **Python 3.11+** - Runtime environment

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **JSON Files** - Data persistence (POC simplicity)

---

## Component Architecture

### 1. Frontend Components

#### Dashboard Page (`/dashboard`)
- **Purpose**: Display all invoices in a table format
- **Features**:
  - Invoice listing with status, fraud scores, totals
  - Filtering by status
  - Navigation to detail pages
  - Link to flagged invoices

#### Flagged Invoices Page (`/flagged`)
- **Purpose**: Show high-risk invoices requiring review
- **Features**:
  - List of invoices with fraud_score >= 0.7
  - Fraud reasons display
  - Quick access to detail view

#### Pending Review Page (`/pending`)
- **Purpose**: Manager review workflow for pending invoices
- **Features**:
  - List of invoices with status "pending" (fraud_score 0.4-0.7)
  - Invoice details (items, totals, fraud reasons)
  - Approve button (changes status to "approved")
  - Deny button (changes status to "rejected" with optional reason)
  - View Details link to full invoice page
  - Empty state when no pending invoices

#### Invoice Detail Page (`/invoice/[id]`)
- **Purpose**: Complete invoice information with fraud analysis
- **Features**:
  - Full invoice details (items, totals, dates)
  - Fraud score and reasons display
  - Audit trail/timeline viewer
  - Approve/Deny buttons (if status is "pending")
  - Escalate button (if status is not "pending" or "escalated")

#### Home Page (`/`)
- **Purpose**: Process new invoices
- **Features**:
  - Trigger invoice generation
  - Display processing results
  - Link to dashboard

### 2. Backend Components

#### FastAPI Application (`main.py`)
- **Responsibilities**:
  - HTTP request handling
  - CORS configuration
  - Route definitions
  - Error handling
  - Data persistence

#### Invoice Workflow (`workflows/invoice_flow.py`)
- **Type**: LangGraph StateGraph
- **Nodes**:
  1. **Invoicing Node**: Generates invoice from event
  2. **Fraud Detection Node**: Analyzes for fraud using LLM-assisted analysis (with rule-based fallback)
  3. **Decision Node**: Makes final status decision using rule-based thresholds (score < 0.4: approved, 0.4-0.69: pending, >= 0.7: flagged)
- **State Management**: TypedDict with invoice, fraud data, decisions

#### Invoicing Agent (`agents/invoicing_agent.py`)
- **Purpose**: Generate invoice drafts from billable events
- **Technology**: Ollama Llama3 LLM
- **Input**: Billable event + customer history
- **Output**: Structured Invoice object
- **Features**:
  - JSON generation from natural language
  - Fallback to direct event-to-invoice mapping
  - Customer history context

#### Fraud Agent (`agents/fraud_agent.py`)
- **Purpose**: Detect fraud indicators in invoices
- **Technology**: Ollama Llama3 LLM (primary) with rule-based fallback
- **Input**: Invoice + customer history
- **Output**: Fraud score (0.0-1.0) + reasons list
- **Features**:
  - LLM-assisted pattern detection
  - Historical comparison
  - Rule-based fallback (if LLM fails): checks new customer, amount > 2x average, high unit prices, round numbers
  - Decision thresholds are rule-based (defined in workflow): <0.4 approved, 0.4-0.69 pending, >=0.7 flagged

#### Logging Service (`service/logs.py`)
- **Purpose**: JSON-based logging
- **Format**: JSONL (one JSON object per line)
- **Storage**: `/logs/YYYY-MM-DD.jsonl`
- **Events**: Invoice generation, fraud detection, errors

---

## Data Flow

### Use Case 1: Process New Invoice

```
1. User clicks "Process Invoice" on frontend
   ↓
2. Frontend → POST /api/process-invoices
   ↓
3. Next.js API Route → POST http://ai-service:8000/process
   ↓
4. FastAPI receives request
   ↓
5. Load events from /data/events.json
   ↓
6. Get customer history from /data/invoices.json
   ↓
7. Initialize InvoiceWorkflow (lazy)
   ↓
8. Workflow Node 1: Invoicing Agent
   ├─ Connect to Ollama (http://ollama:11434)
   ├─ Generate invoice using Llama3
   └─ Return Invoice object
   ↓
9. Workflow Node 2: Fraud Agent
   ├─ Connect to Ollama
   ├─ Analyze invoice for fraud
   └─ Return fraud_score + reasons
   ↓
10. Workflow Node 3: Decision Node
    ├─ Evaluate fraud_score
    ├─ Set invoice status (approved/pending/flagged)
    └─ Return final decision
    ↓
11. Save invoice to /data/invoices.json
    ↓
12. Log event to /logs/YYYY-MM-DD.jsonl
    ↓
13. Return response to frontend
    ↓
14. Frontend displays result
```

---

## Sequence Flow Diagrams

### Sequence Diagram: Invoice Processing Flow

**The Story**: Let's follow Asha as she processes her first invoice of the day using the AI system.

**What Happens**:
1. **Asha's Action**: Asha clicks "Process Invoice" on her dashboard. The system needs to transform a billable event into a complete invoice with fraud analysis.

2. **Data Gathering**: The backend loads the billable event from `events.json` and retrieves the customer's invoice history to provide context for the AI agents.

3. **The AI Journey Begins**: The LangGraph workflow orchestrates three specialized agents:
   - **Node 1 - Invoice Generation**: The InvoicingAgent asks Ollama (Llama3) to generate a professional invoice from the event data. Ollama returns structured JSON, which the agent validates.
   - **Node 2 - Fraud Detection**: The FraudAgent analyzes the generated invoice, comparing it against historical patterns. It asks Ollama to identify suspicious indicators and calculate a risk score.
   - **Node 3 - Decision Making**: The workflow evaluates the fraud score using rule-based thresholds (< 0.4 = approved, 0.4-0.7 = pending, >= 0.7 = flagged).

4. **Persistence & Logging**: The invoice is saved to `invoices.json`, and every step is logged to the audit trail with a correlation ID for complete traceability.

5. **Asha Sees Results**: Within 30-60 seconds, Asha sees the complete invoice with fraud analysis, decision, and all the details she needs.

**Key Insight**: This entire flow happens automatically - Asha doesn't need to manually check amounts, compare with history, or calculate totals. The AI agents handle it all, and she only reviews the 20% that matter.

The following sequence diagram shows the detailed interaction flow when processing a new invoice:

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🌐 Frontend<br/>(Next.js)
    participant API as 🔌 Next.js API Route<br/>(/api/process-invoices)
    participant Backend as ⚙️ FastAPI Backend<br/>(main.py)
    participant Workflow as 🔄 InvoiceWorkflow<br/>(LangGraph)
    participant InvAgent as 📝 InvoicingAgent
    participant FraudAgent as 🔍 FraudAgent
    participant Ollama as 🤖 Ollama<br/>(Llama3)
    participant Storage as 💾 Data Storage<br/>(JSON Files)
    participant Logs as 📋 Logging Service

    User->>Frontend: 1. Click "Process Invoice"
    Frontend->>API: 2. POST /api/process-invoices
    API->>Backend: 3. POST /process<br/>(http://ai-service:8000)
    
    Backend->>Storage: 4. Load events.json
    Storage-->>Backend: 5. Return events
    
    Backend->>Storage: 6. Load invoices.json<br/>(for customer history)
    Storage-->>Backend: 7. Return customer history
    
    Backend->>Workflow: 8. Initialize workflow<br/>(lazy initialization)
    Workflow-->>Backend: 9. Workflow ready
    
    Backend->>Workflow: 10. run(event, customer_history)
    
    Note over Workflow: Node 1: Invoicing
    Workflow->>InvAgent: 11. generate_invoice(event, history)
    InvAgent->>Ollama: 12. LLM Request: Generate Invoice<br/>(Prompt + Event Data)
    Ollama-->>InvAgent: 13. JSON Invoice Response
    InvAgent->>InvAgent: 14. Parse & Validate JSON
    InvAgent-->>Workflow: 15. Invoice Object
    
    Note over Workflow: Node 2: Fraud Detection
    Workflow->>FraudAgent: 16. analyze_fraud(invoice, history)
    FraudAgent->>Ollama: 17. LLM Request: Analyze Fraud<br/>(Prompt + Invoice + History)
    Ollama-->>FraudAgent: 18. Fraud Analysis Response<br/>(score + reasons)
    FraudAgent->>FraudAgent: 19. Parse & Validate JSON
    FraudAgent-->>Workflow: 20. {fraud_score, fraud_reasons}
    
    Note over Workflow: Node 3: Decision
    Workflow->>Workflow: 21. Evaluate fraud_score<br/>Set invoice.status
    Workflow->>Workflow: 22. decision = "approved" | "pending" | "flagged"
    
    Workflow-->>Backend: 23. Return result<br/>{invoice, fraud_score, decision}
    
    Backend->>Storage: 24. Save invoice to invoices.json
    Storage-->>Backend: 25. Confirmation
    
    Backend->>Logs: 26. Log workflow_completed event
    Logs-->>Backend: 27. Logged
    
    Backend-->>API: 28. HTTP 200 Response<br/>{invoice, fraud_score, fraud_reasons, decision}
    API-->>Frontend: 29. Return JSON response
    Frontend->>Frontend: 30. Update UI<br/>Display invoice result
    Frontend-->>User: 31. Show invoice details<br/>+ fraud analysis
```

### Sequence Diagram: View Invoice Dashboard

**The Story**: Asha opens her dashboard to see all invoices at a glance.

**What Happens**:
1. **Asha Navigates**: Asha clicks on "Dashboard" in the navigation menu.
2. **Data Retrieval**: The frontend requests all invoices from the backend.
3. **Simple Read**: The backend reads `invoices.json` and returns the complete list.
4. **Visual Display**: The frontend renders a beautiful table showing all invoices with their status, fraud scores, and totals.

**Key Insight**: This is a simple read operation - no AI processing, just fast data retrieval and display. Asha can quickly see the state of all invoices.

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🌐 Frontend<br/>(Next.js)
    participant Backend as ⚙️ FastAPI Backend
    participant Storage as 💾 Data Storage<br/>(invoices.json)

    User->>Frontend: 1. Navigate to /dashboard
    Frontend->>Backend: 2. GET /api/invoices<br/>(http://localhost:8000)
    Backend->>Storage: 3. Read invoices.json
    Storage-->>Backend: 4. Return invoices array
    Backend-->>Frontend: 5. HTTP 200<br/>{invoices: [...]}
    Frontend->>Frontend: 6. Render invoice table
    Frontend-->>User: 7. Display dashboard<br/>with all invoices
```

### Sequence Diagram: View Flagged Invoices

**The Story**: Asha wants to focus on high-risk invoices that need immediate attention.

**What Happens**:
1. **Asha's Focus**: Asha clicks "View Flagged" to see only high-risk invoices (fraud score >= 0.7).
2. **Smart Filtering**: The backend loads all invoices, then filters to show only those with status "flagged".
3. **Focused View**: Asha sees only the invoices that need her attention, each showing fraud reasons and risk scores.

**Key Insight**: Instead of scrolling through 100 invoices, Asha sees only the critical ones. The system does the filtering, so she can focus on what matters.

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🌐 Frontend<br/>(Next.js)
    participant Backend as ⚙️ FastAPI Backend
    participant Storage as 💾 Data Storage<br/>(invoices.json)

    User->>Frontend: 1. Navigate to /flagged
    Frontend->>Backend: 2. GET /api/invoices/flagged/list
    Backend->>Storage: 3. Read invoices.json
    Storage-->>Backend: 4. Return all invoices
    Backend->>Backend: 5. Filter: status == "flagged"
    Backend-->>Frontend: 6. HTTP 200<br/>{invoices: [flagged...]}
    Frontend->>Frontend: 7. Render flagged invoices
    Frontend-->>User: 8. Display flagged invoices<br/>with fraud reasons
```

### Sequence Diagram: View Invoice Details

**The Story**: Asha sees a flagged invoice and wants to understand why it was flagged.

**What Happens**:
1. **Asha's Investigation**: Asha clicks "View Details" on a suspicious invoice.
2. **Data Lookup**: The system finds the specific invoice by ID from the stored invoices.
3. **Complete Picture**: Asha sees the full invoice details, fraud analysis, reasons, and can view the audit trail.

**Key Insight**: Every invoice has complete traceability. Asha can see exactly why the AI flagged it, what the fraud reasons are, and trace back through the entire processing history.

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🌐 Frontend<br/>(Next.js)
    participant Backend as ⚙️ FastAPI Backend
    participant Storage as 💾 Data Storage<br/>(invoices.json)

    User->>Frontend: 1. Click "View Details"<br/>on invoice
    Frontend->>Backend: 2. GET /api/invoices/{invoice_id}
    Backend->>Storage: 3. Read invoices.json
    Storage-->>Backend: 4. Return all invoices
    Backend->>Backend: 5. Find invoice by ID
    alt Invoice Found
        Backend-->>Frontend: 6. HTTP 200<br/>{invoice object}
        Frontend->>Frontend: 7. Render detail page
        Frontend-->>User: 8. Display full invoice<br/>+ fraud analysis
    else Invoice Not Found
        Backend-->>Frontend: 6. HTTP 404<br/>{detail: "Invoice not found"}
        Frontend-->>User: 7. Show error message
    end
```

### Sequence Diagram: Escalate Invoice Flow

**The Story**: Asha finds an invoice that needs senior management review and escalates it.

**What Happens**:
1. **Asha's Decision**: Asha reviews a flagged invoice and decides it needs escalation to her manager.
2. **One-Click Escalation**: Asha clicks "Escalate Invoice" button.
3. **System Updates**: The backend updates the invoice status to "escalated", records the timestamp, and logs the escalation event.
4. **Immediate Feedback**: Asha sees the escalated badge appear, and the button disappears (already escalated).
5. **Audit Trail**: The escalation is logged with timestamp, so there's a complete record of who escalated what and when.

**Key Insight**: Escalation is tracked and logged. The invoice moves to the escalated queue, and the audit trail shows the complete history of actions taken.

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🌐 Frontend<br/>(Next.js)
    participant Backend as ⚙️ FastAPI Backend
    participant Storage as 💾 Data Storage<br/>(invoices.json)
    participant Logs as 📋 Logging Service

    User->>Frontend: 1. Click "Escalate Invoice"<br/>on detail page
    Frontend->>Backend: 2. POST /api/invoices/{id}/escalate
    Backend->>Storage: 3. Read invoices.json
    Storage-->>Backend: 4. Return invoices
    Backend->>Backend: 5. Find invoice by ID
    alt Invoice Found
        Backend->>Storage: 6. Update invoice:<br/>status="escalated"<br/>escalated_at=timestamp<br/>escalated=true
        Storage-->>Backend: 7. Confirmation
        Backend->>Logs: 8. Log invoice_escalated event
        Logs-->>Backend: 9. Logged
        Backend-->>Frontend: 10. HTTP 200<br/>{message, invoice}
        Frontend->>Frontend: 11. Update invoice state<br/>Show escalated badge<br/>Hide escalate button
        Frontend-->>User: 12. Show success message<br/>Display escalated status
    else Invoice Not Found
        Backend-->>Frontend: 6. HTTP 404<br/>{detail: "Invoice not found"}
        Frontend-->>User: 7. Show error message
    end
```

### Sequence Diagram: Error Handling Flow

**The Story**: Sometimes things go wrong. Let's see how the system handles errors gracefully.

**What Happens**:

**Scenario 1: No Events Available**
- Asha tries to process an invoice, but there are no billable events available.
- The system detects this early and returns a clear error message: "No events available".
- Asha knows exactly what's wrong and can take action.

**Scenario 2: Ollama Connection Failed**
- The system tries to call Ollama (the LLM service), but it's not responding.
- The agent catches the connection error, logs it, and returns an error state.
- The workflow handles the error gracefully, and Asha sees a clear error message instead of a crash.

**Scenario 3: LLM Returns Invalid JSON**
- Ollama responds, but the JSON is malformed or incomplete.
- The agent catches the JSON parsing error, logs it, and uses fallback logic.
- The system continues working even when the LLM has issues.

**Scenario 4: Success Path**
- Everything works perfectly, and Asha gets her invoice processed successfully.

**Key Insight**: The system is resilient. Errors are caught at each layer, logged for debugging, and users get clear feedback. The system never crashes - it always handles errors gracefully.

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Frontend as 🌐 Frontend
    participant Backend as ⚙️ FastAPI Backend
    participant Workflow as 🔄 InvoiceWorkflow
    participant Agent as 🤖 AI Agent<br/>(Invoicing/Fraud)
    participant Ollama as 🤖 Ollama

    User->>Frontend: 1. Process Invoice
    Frontend->>Backend: 2. POST /process
    
    alt No Events Available
        Backend->>Backend: 3. Check events.json
        Backend-->>Frontend: 4. HTTP 404<br/>{detail: "No events available"}
        Frontend-->>User: 5. Show error message
    else Ollama Connection Failed
        Backend->>Workflow: 5. Run workflow
        Workflow->>Agent: 6. Call agent
        Agent->>Ollama: 7. LLM Request
        Ollama-->>Agent: 8. Connection Error
        Agent->>Agent: 9. Catch exception
        Agent-->>Workflow: 10. Error state
        Workflow->>Workflow: 11. Set error in state
        Workflow-->>Backend: 12. Return error
        Backend-->>Frontend: 13. HTTP 500<br/>{error: "..."}
        Frontend-->>User: 14. Show error message
    else LLM JSON Parse Error
        Workflow->>Agent: 5. Call agent
        Agent->>Ollama: 6. LLM Request
        Ollama-->>Agent: 7. Invalid JSON Response
        Agent->>Agent: 8. JSONDecodeError
        Agent->>Agent: 9. Log error
        Agent-->>Workflow: 10. Raise ValueError
        Workflow->>Workflow: 11. Catch exception<br/>Set error state
        Workflow-->>Backend: 12. Return error
        Backend-->>Frontend: 13. HTTP 500<br/>{error: "Failed to parse..."}
        Frontend-->>User: 14. Show error message
    else Success
        Backend->>Workflow: 5. Run workflow
        Workflow-->>Backend: 6. Success result
        Backend-->>Frontend: 7. HTTP 200<br/>{invoice, ...}
        Frontend-->>User: 8. Show success
    end
```

---

## Component Interaction Labels

### Key Components and Their Roles

1. **👤 User**: End user interacting with the web interface
2. **🌐 Frontend (Next.js)**: React-based UI with pages for dashboard, flagged invoices, escalated invoices, and detail views
3. **🔌 Next.js API Route**: Server-side API proxy that forwards requests to Python backend
4. **⚙️ FastAPI Backend**: Main API server handling business logic and orchestration
5. **🔄 InvoiceWorkflow (LangGraph)**: State-based workflow orchestrator managing the 3-node process
6. **📝 InvoicingAgent**: AI agent specialized in generating invoices from events
7. **🔍 FraudAgent**: AI agent specialized in fraud detection and risk scoring
8. **🤖 Ollama (Llama3)**: Local LLM service providing AI inference capabilities
9. **💾 Data Storage**: JSON file-based persistence (invoices.json, events.json)
10. **📋 Logging Service**: JSONL-based logging system for audit trails

### Flow Labels

**Request Flow:**
- User action → Frontend → API Route → Backend → Workflow → Agents → Ollama

**Response Flow:**
- Ollama → Agents → Workflow → Backend → API Route → Frontend → User

**Data Persistence:**
- Backend ↔ Storage (read/write invoices and events)
- Backend → Logs (write audit events)

**Error Propagation:**
- Any component can raise errors that bubble up through the chain
- Errors are caught, logged, and returned as HTTP error responses

**Escalation Flow:**
- User action → Frontend → Backend → Storage (update invoice) → Logs → Frontend → User
- Escalation changes invoice status to "escalated" and records timestamp
- Escalated invoices are tracked separately and visible in escalated list

---

## Use Cases

### UC-1: Generate Invoice from Billable Event

**Actor**: User (via Frontend)

**Preconditions**:
- Ollama service running
- Llama3 model pulled
- Events available in `/data/events.json`

**Main Flow**:
1. User clicks "Process Invoice" button
2. System selects first available event (or specified event_id)
3. System retrieves customer's invoice history
4. Invoicing Agent generates invoice draft using LLM
5. Fraud Agent analyzes invoice for fraud indicators using LLM (with rule-based fallback and decision thresholds)
6. Decision Node determines invoice status based on fraud score
7. Invoice is saved to `/data/invoices.json`
8. System returns invoice details, fraud score, and decision

**Postconditions**:
- New invoice created with unique ID
- Invoice status set (approved/pending/flagged/rejected)
- Event logged

**Alternative Flows**:
- **A1**: No events available → Return 404 error
- **A2**: Ollama connection fails → Return error, use fallback
- **A3**: LLM returns invalid JSON → Use fallback invoice generation

### UC-2: View Invoice Dashboard

**Actor**: User

**Preconditions**:
- At least one invoice exists

**Main Flow**:
1. User navigates to `/dashboard`
2. System fetches all invoices from backend
3. System displays invoices in table format
4. User can filter by status
5. User can click to view invoice details

**Postconditions**:
- Dashboard displays current invoice list

### UC-3: Review Flagged Invoice

**Actor**: User

**Preconditions**:
- At least one flagged invoice exists

**Main Flow**:
1. User navigates to `/flagged`
2. System fetches flagged invoices (fraud_score >= 0.7)
3. System displays flagged invoices with fraud reasons
4. User clicks on invoice to view details
5. System shows complete invoice + fraud analysis

**Postconditions**:
- User can review high-risk invoices

### UC-4: View Invoice Details

**Actor**: User

**Preconditions**:
- Invoice ID exists

**Main Flow**:
1. User clicks "View Details" on any invoice
2. System fetches invoice by ID
3. System displays:
   - Invoice header (number, vendor, customer)
   - Line items table
   - Totals (subtotal, tax, total)
   - Fraud score and reasons (if applicable)
   - Status indicator
   - Escalate button (if not already escalated)

**Postconditions**:
- User sees complete invoice information
- Escalate button available if invoice is not escalated

### UC-5: Escalate Invoice

**Actor**: User

**Preconditions**:
- Invoice exists and is not already escalated
- User has access to invoice detail page

**Main Flow**:
1. User navigates to invoice detail page
2. User clicks "Escalate Invoice" button
3. System sends POST request to `/api/invoices/{invoice_id}/escalate`
4. Backend updates invoice status to "escalated"
5. Backend records escalation timestamp (`escalated_at`)
6. Backend logs escalation event
7. System updates UI to show escalated badge
8. Escalate button is hidden (already escalated)
9. Dashboard escalated count increases
10. Invoice appears in escalated invoices list

**Postconditions**:
- Invoice status is "escalated"
- Escalated timestamp recorded
- Invoice visible in escalated list
- Escalated badge displayed on detail page

**Alternative Flows**:
- **A1**: Invoice already escalated → Button not shown
- **A2**: Invoice not found → Return 404 error
- **A3**: Escalation fails → Show error message, maintain original status

### UC-6: View Escalated Invoices

**Actor**: User

**Preconditions**:
- At least one escalated invoice exists

**Main Flow**:
1. User navigates to `/escalated` page
2. System fetches all escalated invoices from backend
3. System displays escalated invoices in table format
4. Each invoice shows:
   - Invoice number
   - Customer name
   - Total amount
   - Escalated timestamp
   - Fraud score (if available)
5. User can click "View Details" to see full invoice

**Postconditions**:
- User sees all escalated invoices
- Escalated invoices are clearly identified

**Alternative Flows**:
- **A1**: No escalated invoices → Show empty state message

### UC-7: View Audit Trail

**Actor**: User

**Preconditions**:
- Invoice exists
- Invoice has been processed (has trace events)

**Main Flow**:
1. User navigates to invoice detail page
2. User clicks "Show Audit Trail" button
3. System fetches trace events from backend
4. System displays chronological timeline of events:
   - Workflow events (start, node starts/completions)
   - Agent actions (invoicing, fraud detection)
   - LLM calls
   - System events (invoice created, escalated)
5. Each event shows:
   - Timestamp
   - Event type
   - Level (INFO, WARNING, ERROR)
   - Expandable details
   - Correlation ID
6. Events are color-coded by level
7. User can expand event details to see full context

**Postconditions**:
- User sees complete audit trail
- All agent actions are visible
- Timeline is in chronological order

**Alternative Flows**:
- **A1**: No trace events → Show "No audit trail events" message
- **A2**: Trace retrieval fails → Show error message

### UC-8: Approve Pending Invoice

**Actor**: Manager

**Preconditions**:
- Invoice exists with status "pending"
- Manager has access to pending review page or invoice detail page

**Main Flow**:
1. Manager navigates to pending review page (`/pending`) or invoice detail page
2. Manager reviews invoice details (items, totals, fraud reasons)
3. Manager clicks "Approve" button
4. System sends POST request to `/api/invoices/{invoice_id}/approve`
5. Backend validates invoice status is "pending"
6. Backend updates invoice status to "approved"
7. Backend records approval timestamp (`approved_at`)
8. Backend records approver (`approved_by`)
9. Backend logs approval event
10. System updates UI to show approved status
11. Invoice removed from pending list
12. Dashboard approved count increases

**Postconditions**:
- Invoice status is "approved"
- Approval timestamp recorded
- Invoice removed from pending list
- Approval event logged in audit trail

**Alternative Flows**:
- **A1**: Invoice not pending → Return 400 error
- **A2**: Invoice not found → Return 404 error
- **A3**: Approval fails → Show error message, maintain original status

### UC-9: Deny Pending Invoice

**Actor**: Manager

**Preconditions**:
- Invoice exists with status "pending"
- Manager has access to pending review page or invoice detail page

**Main Flow**:
1. Manager navigates to pending review page (`/pending`) or invoice detail page
2. Manager reviews invoice details (items, totals, fraud reasons)
3. Manager clicks "Deny" button
4. System prompts for optional denial reason
5. Manager enters reason (optional) and confirms
6. System sends POST request to `/api/invoices/{invoice_id}/deny` with reason
7. Backend validates invoice status is "pending"
8. Backend updates invoice status to "rejected"
9. Backend records rejection timestamp (`rejected_at`)
10. Backend records rejector (`rejected_by`)
11. Backend saves rejection reason (if provided)
12. Backend logs denial event
13. System updates UI to show rejected status
14. Invoice removed from pending list

**Postconditions**:
- Invoice status is "rejected"
- Rejection timestamp recorded
- Rejection reason saved (if provided)
- Invoice removed from pending list
- Denial event logged in audit trail

**Alternative Flows**:
- **A1**: Invoice not pending → Return 400 error
- **A2**: Invoice not found → Return 404 error
- **A3**: Denial fails → Show error message, maintain original status
- **A4**: Manager cancels reason prompt → No action taken

### UC-10: View Pending Invoices

**Actor**: Manager

**Preconditions**:
- At least one pending invoice exists (or none)

**Main Flow**:
1. Manager navigates to `/pending` page
2. System fetches all pending invoices from backend
3. System displays pending invoices in card format
4. Each invoice shows:
   - Invoice number
   - Customer name
   - Total amount
   - Fraud score
   - Invoice items
   - Fraud reasons (if any)
5. Manager can click "View Details" to see full invoice
6. Manager can approve or deny directly from the list

**Postconditions**:
- Manager sees all pending invoices
- Pending invoices are clearly identified
- Manager can take action on each invoice

**Alternative Flows**:
- **A1**: No pending invoices → Show empty state message

---

## API Reference

### POST /process
**Description**: Process a billable event into an invoice

**Request Body**:
```json
{
  "event_id": "event-001"  // Optional
}
```

**Response**:
```json
{
  "invoice": {
    "id": "inv-abc123",
    "invoice_number": "INV-2024-001",
    "vendor": "Cloud Services Inc",
    "customer": "Acme Corp",
    "date": "2024-01-15",
    "due_date": "2024-02-14",
    "items": [...],
    "subtotal": 37.44,
    "tax": 3.74,
    "total": 41.18,
    "status": "approved",
    "fraud_score": 0.15,
    "fraud_reasons": []
  },
  "fraud_score": 0.15,
  "fraud_reasons": [],
  "decision": "approved",
  "error": null
}
```

### GET /api/invoices
**Description**: Get all invoices, optionally filtered by status

**Query Parameters**:
- `status` (optional): Filter by status (draft, pending, approved, flagged, rejected)

**Response**:
```json
{
  "invoices": [
    {
      "id": "inv-001",
      "invoice_number": "INV-2024-001",
      ...
    }
  ]
}
```

### GET /api/invoices/{invoice_id}
**Description**: Get specific invoice by ID

**Response**:
```json
{
  "id": "inv-001",
  "invoice_number": "INV-2024-001",
  ...
}
```

### GET /api/invoices/flagged/list
**Description**: Get all flagged invoices

**Response**:
```json
{
  "invoices": [
    {
      "id": "inv-003",
      "status": "flagged",
      "fraud_score": 0.85,
      "fraud_reasons": [...]
    }
  ]
}
```

### POST /api/invoices/{invoice_id}/escalate
**Description**: Escalate an invoice for manual review

**Response**:
```json
{
  "message": "Invoice escalated successfully",
  "invoice": {
    "id": "inv-001",
    "status": "escalated",
    "escalated_at": "2024-01-15T10:30:00",
    "escalated": true,
    ...
  }
}
```

### GET /api/invoices/escalated/list
**Description**: Get all escalated invoices

**Response**:
```json
{
  "invoices": [
    {
      "id": "inv-001",
      "status": "escalated",
      "escalated_at": "2024-01-15T10:30:00",
      "escalated": true,
      ...
    }
  ]
}
```

### GET /api/invoices/{invoice_id}/trace
**Description**: Get audit trail/timeline for a specific invoice

**Response**:
```json
{
  "invoice_id": "inv-abc123",
  "invoice_number": "INV-2024-001",
  "trace": [
    {
      "timestamp": "2024-01-15T10:00:00",
      "level": "INFO",
      "event_type": "workflow_started",
      "correlation_id": "wf-abc123",
      "data": {...}
    },
    ...
  ],
  "event_count": 15
}
```

### GET /api/workflow/graph
**Description**: Get workflow graph structure information

**Response**:
```json
{
  "nodes": [...],
  "edges": [...],
  "entry_point": "invoicing"
}
```

### GET /api/events
**Description**: Get all billable events

**Response**:
```json
{
  "events": [
    {
      "id": "event-001",
      "customer": "Acme Corp",
      "service": "Cloud Hosting",
      ...
    }
  ]
}
```

### GET /api/invoices/pending/list
**Description**: Get all pending invoices awaiting manager review

**Response**:
```json
{
  "invoices": [
    {
      "id": "inv-xxx",
      "invoice_number": "INV-2024-001",
      "status": "pending",
      "fraud_score": 0.55,
      "fraud_reasons": ["New customer", "High amount"],
      ...
    }
  ]
}
```

---

### POST /api/reset/cleanup
**Description**: Clear all invoices from the system. Keeps events.json intact.

**Response**:
```json
{
  "message": "Successfully cleared 10 invoices",
  "deleted_count": 10
}
```

**Use Case**: Start fresh before seeding demo data or resetting to empty state.

---

### POST /api/reset/seed
**Description**: Create comprehensive seed data covering all use cases.

**Distribution**:
- 20 approved invoices (80% - low risk, auto-approved)
- 3 pending invoices (moderate risk, awaiting manager review)
- 2 flagged invoices (high risk, fraud detected)
- 1 escalated invoice (previously flagged, now escalated)
- 8 pod-specific test invoices (for Pod 1, 2, 7, 10)

**Total**: 34 invoices covering all 10 use cases (UC-1 through UC-10) plus pod-specific test data

**Response**:
```json
{
  "message": "Seed data created successfully",
  "total_invoices": 34,
  "status_breakdown": {
    "approved": 20,
    "pending": 3,
    "flagged": 2,
    "escalated": 1
  },
  "invoices": [...]
}
```

**Use Case**: Populate system with demo data for POC demonstrations.

---

### POST /api/reset
**Description**: Reset the system: clear all invoices and create fresh seed data in one call.

**Response**:
```json
{
  "message": "System reset successfully",
  "deleted_count": 10,
  "created_count": 34,
  "status_breakdown": {
    "approved": 20,
    "pending": 3,
    "flagged": 2,
    "escalated": 1
  },
  "invoices": [...]
}
```

**Use Case**: Perfect for starting fresh for POC demonstrations or resetting to known state for testing.

---

## Test Cases

### TC-1: Invoice Generation Flow

**Test ID**: TC-1  
**Test Name**: Successful Invoice Generation  
**Priority**: High

**Steps**:
1. Start all Docker services
2. Pull Llama3 model: `docker exec -it smart-invoice-ollama ollama pull llama3`
3. Wait for services to be ready
4. Send POST request to `/process`:
   ```bash
   curl -X POST http://localhost:8000/process \
     -H "Content-Type: application/json" \
     -d '{}'
   ```

**Expected Result**:
- Status code: 200
- Response contains valid invoice object
- Invoice has `id`, `invoice_number`, `total`
- `fraud_score` is between 0.0 and 1.0
- Invoice saved to `/data/invoices.json`

**Verification**:
```bash
# Check invoice was saved
cat ai-service/data/invoices.json | jq '.[-1]'

# Check log was created
ls -la ai-service/logs/
```

---

### TC-2: Invoice Dashboard Display

**Test ID**: TC-2  
**Test Name**: Dashboard Loads All Invoices  
**Priority**: High

**Steps**:
1. Ensure at least one invoice exists
2. Open browser to `http://localhost:3000/dashboard`
3. Wait for page to load

**Expected Result**:
- Dashboard displays invoice table
- All invoices visible with:
  - Invoice number
  - Customer name
  - Total amount
  - Status badge
  - Fraud score percentage
- "View Details" links work

**Verification**:
```bash
# Verify API returns invoices
curl http://localhost:8000/api/invoices | jq '.invoices | length'
```

---

### TC-3: Flagged Invoices Filter

**Test ID**: TC-3  
**Test Name**: Flagged Invoices Page Shows Only High-Risk Invoices  
**Priority**: Medium

**Steps**:
1. Process multiple invoices (some should be flagged)
2. Navigate to `http://localhost:3000/flagged`
3. Verify displayed invoices

**Expected Result**:
- Only invoices with `status == "flagged"` are shown
- Each invoice displays fraud score >= 70%
- Fraud reasons are visible
- "View Full Details" links work

**Verification**:
```bash
# Check flagged invoices via API
curl http://localhost:8000/api/invoices/flagged/list | jq '.invoices[] | .fraud_score'
# All should be >= 0.7
```

---

### TC-4: Invoice Detail View

**Test ID**: TC-4  
**Test Name**: Invoice Detail Page Shows Complete Information  
**Priority**: High

**Steps**:
1. Get an invoice ID from dashboard
2. Navigate to `http://localhost:3000/invoice/{invoice_id}`
3. Review displayed information

**Expected Result**:
- Invoice header visible (number, vendor, customer)
- All line items displayed in table
- Totals section shows subtotal, tax, total
- If fraud_score >= 0.4, fraud alert section visible
- Fraud reasons listed (if any)
- Status badge displayed

**Verification**:
```bash
# Get invoice details via API
curl http://localhost:8000/api/invoices/{invoice_id} | jq
```

---

### TC-5: Fraud Detection Accuracy

**Test ID**: TC-5  
**Test Name**: Fraud Agent Detects High-Risk Invoices  
**Priority**: High

**Steps**:
1. Process invoice with unusually high amount (e.g., event-003)
2. Check fraud score in response

**Expected Result**:
- Invoice with high amount gets fraud_score >= 0.7
- Fraud reasons include amount-related warnings
- Invoice status is "flagged"

**Test Data**:
```json
{
  "id": "event-003",
  "customer": "Suspicious Co",
  "service": "Premium Support",
  "quantity": 100,
  "unit_price": 500.0,
  "total": 50000.0
}
```

**Verification**:
```bash
# Process specific event
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"event_id": "event-003"}' | jq '.fraud_score'
# Should be >= 0.7
```

---

### TC-6: Error Handling - No Events

**Test ID**: TC-6  
**Test Name**: System Handles Missing Events Gracefully  
**Priority**: Medium

**Steps**:
1. Temporarily rename `/data/events.json`
2. Send POST to `/process`
3. Restore file

**Expected Result**:
- Status code: 404
- Error message: "No events available"
- No crash or exception

**Verification**:
```bash
# Test error response
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}'
# Should return 404 with error message
```

---

### TC-7: Ollama Connection Failure

**Test ID**: TC-7  
**Test Name**: System Handles Ollama Unavailability  
**Priority**: Medium

**Steps**:
1. Stop Ollama container: `docker stop smart-invoice-ollama`
2. Attempt to process invoice
3. Restart Ollama

**Expected Result**:
- System attempts connection
- Error logged appropriately
- User receives error message
- No crash

**Verification**:
```bash
# Check logs for connection errors
docker logs smart-invoice-ai | grep -i ollama
```

---

### TC-8: Data Persistence

**Test ID**: TC-8  
**Test Name**: Invoices Persist After Container Restart  
**Priority**: High

**Steps**:
1. Process several invoices
2. Stop containers: `docker-compose down`
3. Restart containers: `docker-compose up -d`
4. Check invoices still exist

**Expected Result**:
- All previously created invoices still available
- Invoice IDs unchanged
- Data intact in `/data/invoices.json`

**Verification**:
```bash
# Before restart
curl http://localhost:8000/api/invoices | jq '.invoices | length'

# After restart
curl http://localhost:8000/api/invoices | jq '.invoices | length'
# Should be same
```

---

### TC-9: Frontend-Backend Integration

**Test ID**: TC-9  
**Test Name**: Frontend Successfully Communicates with Backend  
**Priority**: High

**Steps**:
1. Open frontend: `http://localhost:3000`
2. Click "Process Invoice"
3. Wait for response
4. Navigate to dashboard
5. Verify invoice appears

**Expected Result**:
- Frontend successfully calls backend API
- Invoice processing completes
- New invoice appears in dashboard
- No CORS errors in browser console

**Verification**:
- Check browser console (F12) for errors
- Check network tab for successful API calls
- Verify invoice appears in dashboard

---

### TC-10: Workflow State Management

**Test ID**: TC-10  
**Test Name**: LangGraph Workflow Maintains State Correctly  
**Priority**: High

**Steps**:
1. Process invoice
2. Check workflow execution logs

**Expected Result**:
- All three nodes execute in sequence
- State passed correctly between nodes
- Final state contains all required fields
- No state corruption

**Verification**:
```bash
# Check logs for workflow events
cat ai-service/logs/$(date +%Y-%m-%d).jsonl | grep workflow
```

---

## Deployment Architecture

### Docker Services

#### 1. Ollama Service
- **Image**: `ollama/ollama:latest`
- **Port**: 11434
- **Volume**: `ollama_data` (persists model data)
- **Purpose**: LLM inference server

#### 2. AI Service
- **Base Image**: `python:3.11-slim`
- **Port**: 8000
- **Volumes**:
  - `./ai-service:/app` (code)
  - `./ai-service/data:/app/data` (invoices, events)
  - `./ai-service/logs:/app/logs` (logs)
- **Environment**:
  - `OLLAMA_URL=http://ollama:11434`
- **Purpose**: FastAPI backend

#### 3. Frontend Service
- **Base Image**: `node:18-alpine`
- **Port**: 3000
- **Volumes**:
  - `./frontend:/app` (code)
  - `/app/node_modules` (excluded)
  - `/app/.next` (excluded)
- **Environment**:
  - `NEXT_PUBLIC_BACKEND_URL=http://localhost:8000`
  - `BACKEND_URL=http://ai-service:8000`
- **Purpose**: Next.js frontend

### Network Architecture

```
┌─────────────────────────────────────────┐
│      Docker Network: smart-invoice      │
│                                         │
│  ┌─────────────┐                       │
│  │   Frontend  │                       │
│  │  :3000      │                       │
│  └──────┬──────┘                       │
│         │ HTTP                          │
│  ┌──────▼──────┐                       │
│  │ AI Service  │                       │
│  │  :8000      │                       │
│  └──────┬──────┘                       │
│         │ HTTP                          │
│  ┌──────▼──────┐                       │
│  │   Ollama    │                       │
│  │  :11434     │                       │
│  └─────────────┘                       │
└─────────────────────────────────────────┘
```

### Data Flow in Docker

1. **Client Request**: Browser → Frontend Container (port 3000)
2. **API Route**: Frontend Container → AI Service Container (via service name)
3. **LLM Request**: AI Service Container → Ollama Container (via service name)
4. **Response**: Reverse path back to browser

---

## Performance Considerations

### Expected Behavior

1. **First Request**: 10-30 seconds
   - Ollama loads model into memory
   - LLM inference is slower on first call

2. **Subsequent Requests**: 3-10 seconds
   - Model already in memory
   - Faster inference

3. **Concurrent Requests**: May queue
   - Ollama processes requests sequentially
   - Consider request queuing for production

### Performance Benchmarks

- **Invoice Processing**: ~30-60 seconds (includes LLM calls, optimized)
- **Fraud Analysis**: ~15-30 seconds (LLM dependent, optimized)
- **API Response Time**: <100ms (excluding LLM)
- **Dashboard Load**: <500ms
- **Audit Trail Retrieval**: <200ms

**Note**: Performance optimizations applied include shortened prompts (~60% reduction), limited customer history (last 2 invoices), compact JSON formatting, and optimized LLM parameters (temperature=0.1, timeout=60s).

### Optimization Opportunities

- **Model Caching**: Ollama keeps model in memory
- **Connection Pooling**: Reuse Ollama connections
- **Async Processing**: Queue long-running tasks
- **Caching**: Cache customer history lookups
- **Parallel Agent Execution**: Where agents are independent
- **LLM Response Caching**: Cache identical requests
- **Database Indexing**: For faster queries (when migrated from JSON)
- **CDN**: For static frontend assets
- **Connection Pooling**: Efficient database connections

---

## Security Considerations

### Current State (POC)
- ✅ Input validation (Pydantic models)
- ✅ Error message sanitization
- ✅ CORS configuration
- ✅ Environment variable management
- ✅ Logging without sensitive data
- ⚠️ No authentication/authorization
- ⚠️ No rate limiting
- ⚠️ JSON file storage (not production-ready)

### Production Recommendations

#### Authentication & Authorization
- Add OAuth2/JWT authentication
- Role-based access control (RBAC)
- Multi-factor authentication (MFA) for sensitive operations
- Service-to-service authentication

#### Data Security
- Encryption at rest (encrypt sensitive data in databases/files)
- Encryption in transit (HTTPS/TLS)
- PII handling (special handling for personally identifiable information)
- Data masking (mask sensitive data in logs and responses)
- Secure secrets management (AWS Secrets Manager, HashiCorp Vault)

#### Input Validation & Sanitization
- Input validation (validate all inputs with Pydantic models)
- SQL injection prevention (use parameterized queries)
- XSS prevention (sanitize user inputs)
- Rate limiting (prevent abuse and DoS attacks)
- Input size limits (limit payload sizes)

#### LLM Security
- Prompt injection prevention (validate and sanitize user inputs in prompts)
- Output validation (validate LLM outputs before processing)
- Content filtering (filter sensitive or inappropriate content)
- Model isolation (isolate different models/environments)
- API key security (secure storage of LLM API keys)

#### Network Security
- Network segmentation (isolate services in separate networks)
- Firewall rules (restrict network access)
- VPN/Private Networks (use private networks for internal communication)
- DDoS protection (protection against distributed denial of service)

---

## Monitoring and Logging

### Log Locations
- **Application Logs**: `ai-service/logs/YYYY-MM-DD.jsonl`
- **Docker Logs**: `docker-compose logs`
- **Ollama Logs**: `docker logs smart-invoice-ollama`

### Key Metrics to Monitor
- Invoice processing time
- Fraud detection accuracy
- Ollama response times
- Error rates
- API request counts

### Log Events
- `invoice_generated`: New invoice created
- `fraud_analysis_completed`: Fraud check finished
- `workflow_completed`: Full workflow finished
- `workflow_error`: Workflow failure
- `api_error`: API endpoint error

### Metrics to Track
- Request rates
- Processing times
- Error rates
- LLM call latencies
- Agent success rates
- Decision distributions

### Logging Best Practices
- Structured JSON logs for easy parsing
- Correlation IDs to track requests across services
- Error stack traces for debugging
- Performance metrics for optimization
- User actions for audit trail

### Alerting
- Error rate thresholds
- Processing time spikes
- Service health monitoring
- Resource utilization alerts

---

## Troubleshooting Guide

### Issue: Ollama Connection Failed
**Symptoms**: Error connecting to Ollama
**Solutions**:
1. Check Ollama is running: `docker ps | grep ollama`
2. Verify model is pulled: `docker exec smart-invoice-ollama ollama list`
3. Check OLLAMA_URL environment variable
4. Test connection: `curl http://ollama:11434/api/tags`

### Issue: Frontend Can't Reach Backend
**Symptoms**: Network errors in browser console
**Solutions**:
1. Verify backend is running: `curl http://localhost:8000/health`
2. Check CORS settings in `main.py`
3. Verify environment variables in docker-compose.yml
4. Check network connectivity: `docker network inspect smart-invoice-network`

### Issue: Slow Invoice Processing
**Symptoms**: Requests take >30 seconds
**Solutions**:
1. Check Ollama model is loaded: `docker logs smart-invoice-ollama`
2. Verify model is in memory (not loading from disk each time)
3. Check system resources: `docker stats`
4. Consider using smaller/faster model for POC

---

## Future Enhancements

### Short-term
- [ ] Add more billable events
- [ ] Improve fraud detection rules
- [ ] Add invoice export (PDF, CSV)
- [ ] Batch processing support

### Long-term
- [ ] Database migration (PostgreSQL)
- [ ] User authentication
- [ ] Real-time event streaming
- [ ] Advanced ML models
- [ ] Multi-tenant support
- [ ] API rate limiting
- [ ] Webhook notifications

---

## Appendix

### A. Environment Variables

**Backend**:
- `OLLAMA_URL`: Ollama service URL (default: `http://localhost:11434`)

**Frontend**:
- `NEXT_PUBLIC_BACKEND_URL`: Backend URL for client-side (default: `http://localhost:8000`)
- `BACKEND_URL`: Backend URL for server-side (default: `http://localhost:8000`)

### B. File Structure

```
smart-invoice-poc/
├── frontend/
│   ├── app/
│   │   ├── dashboard/
│   │   ├── flagged/
│   │   ├── invoice/[id]/
│   │   └── api/
│   └── lib/
├── ai-service/
│   ├── agents/
│   ├── workflows/
│   ├── schema/
│   ├── data/
│   ├── logs/
│   └── service/
└── docker-compose.yml
```

### C. Key Dependencies

**Backend**:
- fastapi==0.104.1
- langchain==0.1.20
- langchain-community==0.0.38
- langgraph==0.0.40
- pydantic>=2.9.0

**Frontend**:
- next@^14.0.0
- react@^18.2.0
- typescript@^5.0.0
- tailwindcss@^3.3.0

---

## Dashboard Statistics Verification Checklist

### Dashboard Page: /dashboard

Verify the dashboard displays statistics correctly:

- [ ] **Statistics Cards Section**: Five cards displayed at top of page
  - [ ] Total Invoices card (blue) with correct count
  - [ ] Auto-Approved card (green) with count of approved invoices
  - [ ] Flagged card (red) with count of flagged invoices
  - [ ] Pending Review card (yellow) with count of pending invoices
  - [ ] Escalated card (purple) with count of escalated invoices

- [ ] **Statistics Accuracy**: Counts match actual invoice data
  - [ ] Total count equals number of invoices in table
  - [ ] Auto-approved count equals invoices with status "approved"
  - [ ] Flagged count equals invoices with status "flagged"
  - [ ] Pending count equals invoices with status "pending"

- [ ] **Statistics Updates**: Counts update when new invoices are processed
  - [ ] Process new invoice and verify counts update
  - [ ] Statistics reflect real-time data from API

- [ ] **Responsive Design**: Statistics cards adapt to screen size
  - [ ] 1 column layout on mobile devices
  - [ ] 5 column layout on desktop/tablet

- [ ] **Invoice Escalation Functionality**:
  - [ ] Escalate endpoint: POST /api/invoices/{invoice_id}/escalate
  - [ ] Escalate button visible on invoice detail page (if not escalated)
  - [ ] Escalation changes status to "escalated"
  - [ ] Escalated timestamp recorded (escalated_at field)
  - [ ] Escalated badge displays on detail page
  - [ ] Escalated invoice appears in escalated list
  - [ ] Escalated count updates on dashboard
  - [ ] Escalated status persists after page refresh

- [ ] **Audit Trail / Governance**:
  - [ ] Trace endpoint: GET /api/invoices/{invoice_id}/trace
  - [ ] Audit trail button visible on invoice detail page
  - [ ] Timeline shows all events in chronological order
  - [ ] Events include: workflow events, agent actions, LLM calls, escalations
  - [ ] Each event shows timestamp, agent, action, status, details
  - [ ] Correlation IDs track related events
  - [ ] Events color-coded by level (INFO, WARNING, ERROR)
  - [ ] Event details expandable for full context
  - [ ] Processing times logged for performance monitoring

## API Response Verification Checklist

### Main Endpoint: POST /process

Verify the response includes all required components:

- [ ] **Invoice Object**: Complete invoice with all fields
  - Contains: `id`, `invoice_number`, `vendor`, `customer`, `date`, `due_date`
  - Contains: `items[]`, `subtotal`, `tax`, `total`
  - Contains: `status`, `fraud_score`, `fraud_reasons`, `created_at`

- [ ] **Numeric Risk Score**: `fraud_score` as float (0.0 to 1.0)
  - Range: 0.0 (no risk) to 1.0 (highest risk)
  - Used for decision logic: <0.4 approved, 0.4-0.7 pending, >=0.7 flagged

- [ ] **Llama-Generated Reasons**: `fraud_reasons` as JSON array
  - Generated by Ollama Llama3 model via FraudAgent
  - Array of human-readable strings explaining fraud indicators
  - Examples: "Unusually high amount compared to history", "New customer"

- [ ] **Decision Field**: `decision` string
  - Values: "approved", "pending", "flagged", "rejected", "error"
  - Matches the `invoice.status` field

- [ ] **Error Handling**: `error` field
  - `null` on successful processing
  - Error message string on failure

### Response Structure Validation:

```json
{
  "invoice": { /* Complete invoice object */ },
  "fraud_score": 0.15,  // ← Numeric (0.0-1.0)
  "fraud_reasons": [     // ← Llama-generated array
    "Reason 1",
    "Reason 2"
  ],
  "decision": "approved", // ← Decision string
  "error": null           // ← Error handling
}
```

### Testing Commands:

```bash
# Full response
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}' | jq

# Verify specific fields
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}' | jq '{invoice: .invoice, fraud_score: .fraud_score, fraud_reasons: .fraud_reasons, decision: .decision}'
```

---

**Document Version**: 2.0  
**Last Updated**: 2025
**Maintained By**: Raj Avasarala  
**Status**: Technical Architecture Reference

**Related Documentation**:
- [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) - Complete documentation index

