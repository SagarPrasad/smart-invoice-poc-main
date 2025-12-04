# Smart Invoice POC

AI-powered invoice generation and fraud detection system built with Next.js 14 and Python FastAPI, using LangGraph workflows and Ollama Llama3. Fraud detection uses LLM-assisted analysis with rule-based decision thresholds.

## Overview

This POC demonstrates an intelligent invoice processing system that:
- Generates invoices from billable events using AI agents
- Detects fraud indicators using LLM-assisted analysis with rule-based decision thresholds
- Orchestrates multi-step workflows with LangGraph
- Provides a modern dashboard for invoice management

## Architecture

```
smart-invoice-poc/
├── frontend/          # Next.js 14 (App Router) React application
│   ├── app/
│   │   ├── dashboard/     # Invoice dashboard (table view)
│   │   ├── flagged/       # Flagged invoices page
│   │   ├── pending/       # Pending review page (manager approval)
│   │   ├── escalated/     # Escalated invoices page
│   │   ├── invoice/[id]/  # Invoice detail page (with audit trail)
│   │   └── api/           # API routes
│   └── lib/               # Shared types and utilities
└── ai-service/        # Python FastAPI + LangGraph + Ollama
    ├── agents/            # AI agents (invoicing, fraud)
    ├── workflows/         # LangGraph workflows
    ├── schema/            # Pydantic models
    ├── data/              # Mock data (invoices, events)
    │   ├── events.json    # Billable events (5 sample events)
    │   └── invoices.json  # Historical invoices
    └── service/           # Logging service (audit trail)
```

**For detailed architecture, see**: [ARCHITECTURE.md](ARCHITECTURE.md)  
**For all use cases, see**: [ARCHITECTURE.md#use-cases](ARCHITECTURE.md#use-cases)  
**For documentation index, see**: [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)

## System Requirements

**Minimum**: 8GB RAM, 2 CPU cores, 15GB free disk space  
**Recommended**: 16GB RAM, 4+ CPU cores, 20GB+ free disk space  
**Internet**: Moderate speed (5-10 Mbps) for initial model download (~4.7GB, 5-10 minutes)

⚠️ **Important**: Choose either Docker OR local installation - do not mix both methods as they can conflict.

For detailed requirements, see [GETTING_STARTED.md#system-requirements](GETTING_STARTED.md#system-requirements).

## Quick Start

**New to the project?** Start here: **[GETTING_STARTED.md](GETTING_STARTED.md)**

**🎓 Attending a workshop?** See: **[WORKSHOP_PREP.md](WORKSHOP_PREP.md)** - Pre-workshop preparation guide

**Want automated setup?** Run: `./setup.sh`

### Option 1: Automated Setup (Recommended)

Use our setup script for the easiest experience:

```bash
./setup.sh
```

This script automatically:
- Checks prerequisites (Docker, ports, etc.)
- Starts all services
- Downloads and configures the Ollama model
- Verifies everything is working

### Option 2: Docker Compose (Manual)

1. **Start all services:**
   ```bash
   docker-compose up -d
   ```

2. **Wait for Ollama to start (about 30 seconds), then pull Llama3 model:**
   ```bash
   # Check if Ollama is ready
   docker logs smart-invoice-ollama
   
   # Pull the llama3 model (this may take a few minutes)
   docker exec -it smart-invoice-ollama ollama pull llama3
   ```

   **Note:** The first time you run this, pulling the model may take 5-10 minutes depending on your internet connection. The model is ~4.7GB.

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Ollama: http://localhost:11434

### Option 2: Manual Setup

⚠️ **Warning**: If you're using Docker (Option 1 or Option 2 above), do NOT also run services locally. Choose one method only to avoid port conflicts and configuration issues.

#### Prerequisites

- Python 3.11+
- Node.js 18+
- Ollama installed and running (http://localhost:11434)
- Llama3 model pulled: `ollama pull llama3` (this may take 5-10 minutes, model is ~4.7GB)

#### 1. Start Ollama

```bash
# Install Ollama from https://ollama.ai
ollama serve
# In another terminal:
ollama pull llama3
```

#### 2. Start the AI Service

```bash
cd ai-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

**Note:** If you see yellow underlines (unresolved imports) in your IDE:
- Make sure you've installed the dependencies: `pip install -r requirements.txt`
- Select the correct Python interpreter in your IDE (the one from your `venv` folder)
- See `ai-service/setup_instructions.md` for detailed troubleshooting

The AI service will run on http://localhost:8000

#### 3. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend will run on http://localhost:3000

## Configuration

### Changing the AI Model

The system uses Ollama with Llama3 by default. To use a different model:

⚠️ **IMPORTANT: Models must be pulled manually before use!**
Ollama does NOT automatically download models. You must pull the model first.

**Step 1: Pull the model**
```bash
# If using Docker:
docker exec -it smart-invoice-ollama ollama pull <model-name>

# If using local Ollama:
ollama pull <model-name>

# Example for llama3:8b:
docker exec -it smart-invoice-ollama ollama pull llama3:8b
```

**Step 2: Verify the model is available**
```bash
docker exec smart-invoice-ollama ollama list  # Docker
ollama list                                    # Local
```

**Step 3: Update configuration**

1. **Edit config file** (recommended for development):
   ```python
   # In ai-service/config.py
   MODEL_NAME = "mistral"  # Change from "llama3" to your preferred model
   ```

2. **Use environment variable** (recommended for production):
   ```bash
   export OLLAMA_MODEL=mistral
   # Or in docker-compose.yml, add to ai-service environment:
   environment:
     - OLLAMA_MODEL=mistral
   ```

**Step 4: Restart the service** ⚠️ **REQUIRED**
```bash
docker-compose restart ai-service
```

⚠️ **IMPORTANT:** You MUST restart the service after changing the config. The workflow caches agents at startup, so changes won't take effect until restart. Without restarting, the service will continue using the old model.

**Step 5: Verify it's working**
```bash
# Easiest way: Check the config endpoint
curl http://localhost:8000/api/config | jq '.model'

# Or view full config:
curl http://localhost:8000/api/config | jq

# Alternative: Check logs to see model being used
docker-compose logs --tail=50 ai-service | grep "model"

# Or test by processing an invoice and check logs
curl -X POST http://localhost:8000/process
docker-compose logs --tail=50 ai-service | grep "model"
```

**Available models:**
- `llama3` (default) - General purpose
- `llama3:8b` - Smaller, faster - Pull with: `ollama pull llama3:8b`
- `llama3:70b` - Larger, more capable - Pull with: `ollama pull llama3:70b`
- `mistral` - Alternative model - Pull with: `ollama pull mistral`
- `codellama` - Code-focused model - Pull with: `ollama pull codellama`

For detailed configuration options, see [`ai-service/README.md#configuration`](ai-service/README.md#configuration).

## Features

### Invoice Generation
- **AI-Powered**: Uses Ollama Llama3 to generate professional invoices from billable events
- **Intelligent Formatting**: Automatically calculates totals, taxes, and due dates
- **Context-Aware**: Considers customer history when generating invoices

### Fraud Detection (LLM-Assisted with Rule-Based Thresholds)
- **Risk Scoring**: Uses LLM (Llama3) to analyze invoices and assign fraud risk scores (0.0 - 1.0)
- **Rule-Based Fallback**: If LLM fails, uses rule-based analysis (new customer, amount > 2x average, high unit prices, round numbers)
- **Rule-Based Decision Thresholds** (defined in code):
  - Score < 0.4: Auto-approved
  - Score 0.4-0.69: Pending manager review
  - Score >= 0.7: Flagged for investigation
- **Pattern Detection**: Identifies suspicious patterns:
  - Unusually high amounts
  - Suspicious unit prices
  - New customers with no history
  - Inconsistent patterns
- **Detailed Reasons**: Provides specific fraud indicators for flagged invoices

### LangGraph Workflow
The system uses a 3-node LangGraph workflow:
1. **Invoicing Node**: Generates invoice draft from billable event
2. **Fraud Detection Node**: Analyzes invoice for fraud indicators
3. **Decision Node**: Makes final decision (approved/pending/flagged/rejected)

### Frontend Dashboard
- **Invoice Table**: View all invoices with status, fraud scores, and totals
- **Flagged Invoices**: Dedicated page for high-risk invoices
- **Detail View**: Complete invoice details with fraud analysis
- **Real-time Processing**: Process new invoices with live status updates

## API Documentation

### Process Invoice
```bash
POST http://localhost:8000/process
Content-Type: application/json
Body: {
  "event_id": "event-001"  # Optional, uses first event if not provided
}
```

Response:
```json
{
  "invoice": { ... },
  "fraud_score": 0.15,
  "fraud_reasons": [],
  "decision": "approved",
  "error": null
}
```

### Get All Invoices
```bash
GET http://localhost:8000/api/invoices?status=flagged
```

### Get Invoice by ID
```bash
GET http://localhost:8000/api/invoices/{invoice_id}
```

### Get Flagged Invoices
```bash
GET http://localhost:8000/api/invoices/flagged/list
```

### Escalate Invoice
```bash
POST http://localhost:8000/api/invoices/{invoice_id}/escalate
```

Escalates an invoice for manual review. Changes status to "escalated" and records escalation timestamp.

**Response:**
```json
{
  "message": "Invoice escalated successfully",
  "invoice": {
    "id": "inv-...",
    "status": "escalated",
    "escalated_at": "2024-01-15T10:30:00",
    "escalated": true,
    ...
  }
}
```

### Get Escalated Invoices
```bash
GET http://localhost:8000/api/invoices/escalated/list
```

### Get Invoice Audit Trail
```bash
GET http://localhost:8000/api/invoices/{invoice_id}/trace
```

Returns chronological timeline of all agent actions, workflow events, and system events for an invoice. Includes timestamps, agent names, actions, and detailed event data.

**Response:**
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

### Get Pending Invoices
```bash
GET http://localhost:8000/api/invoices/pending/list
```

Returns all invoices with status "pending" awaiting manager review.

**Response:**
```json
{
  "invoices": [
    {
      "id": "inv-pending-001",
      "invoice_number": "INV-2024-100",
      "status": "pending",
      "fraud_score": 0.55,
      "fraud_reasons": [...],
      ...
    },
    ...
  ]
}
```

### Approve Pending Invoice
```bash
POST http://localhost:8000/api/invoices/{invoice_id}/approve
```

Approves a pending invoice. Changes status to "approved" and records approval timestamp. Only pending invoices can be approved.

**Response:**
```json
{
  "message": "Invoice approved successfully",
  "invoice": {
    "id": "inv-pending-001",
    "status": "approved",
    "approved_at": "2024-11-17T10:30:00",
    "approved_by": "manager",
    ...
  }
}
```

### Deny Pending Invoice
```bash
POST http://localhost:8000/api/invoices/{invoice_id}/deny
Content-Type: application/json

{
  "reason": "Amount exceeds budget limit"  // Optional
}
```

Denies/rejects a pending invoice. Changes status to "rejected" and records rejection timestamp and reason. Only pending invoices can be denied.

**Response:**
```json
{
  "message": "Invoice denied successfully",
  "invoice": {
    "id": "inv-pending-001",
    "status": "rejected",
    "rejected_at": "2024-11-17T10:35:00",
    "rejected_by": "manager",
    "rejection_reason": "Amount exceeds budget limit",
    ...
  }
}
```

### Get Events
```bash
GET http://localhost:8000/api/events
```

### Get Workflow Graph Info
```bash
GET http://localhost:8000/api/workflow/graph
```

Returns workflow structure with nodes, edges, and state schema.

### Reset System (Cleanup + Seed Data)
```bash
POST http://localhost:8000/api/reset
```

Resets the system by clearing all invoices and creating fresh seed data covering all use cases. Perfect for starting fresh for POC demonstrations.

**Distribution:**
- 20 approved invoices (80% - low risk, auto-approved)
- 3 pending invoices (moderate risk, awaiting manager review)
- 2 flagged invoices (high risk, fraud detected)
- 1 escalated invoice (previously flagged, now escalated)
- 8 pod-specific test invoices (for Pod 1, 2, 7, 10)

**Total:** 34 invoices covering all 10 use cases (UC-1 through UC-10) plus pod-specific test data

**Response:**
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

### Cleanup All Invoices
```bash
POST http://localhost:8000/api/reset/cleanup
```

Clears all invoices from the system. Keeps events.json intact. Useful for starting fresh before seeding demo data.

**Response:**
```json
{
  "message": "Successfully cleared 10 invoices",
  "deleted_count": 10
}
```

### Seed Demo Data
```bash
POST http://localhost:8000/api/reset/seed
```

Creates comprehensive seed data covering all use cases without clearing existing data. Use this if you want to add demo data to existing invoices.

**Response:**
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

### Get Configuration
```bash
GET http://localhost:8000/api/config
```

Returns current AI service configuration including model name, Ollama URL, and LLM parameters.

**Example:**
```bash
curl http://localhost:8000/api/config | jq
```

**Response:**
```json
{
  "model": "llama3:8b",
  "ollama_url": "http://localhost:11434",
  "llm_timeout": 60,
  "llm_temperature": 0.1,
  "model_config": {
    "timeout": 45,
    "temperature": 0.1,
    "description": "Faster, smaller model"
  },
  "description": "Faster, smaller model"
}
```

**Use case:** Quickly verify which model is currently configured and being used.

## Documentation

### Getting Started
- **[GETTING_STARTED.md](GETTING_STARTED.md)**: First-time user guide with automated setup
- **[QUICK_START.md](QUICK_START.md)**: Step-by-step manual setup guide

### Core Documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)**: Complete system architecture, use cases, API reference
- **[OPERATIONS.md](OPERATIONS.md)**: Service management, logs, and troubleshooting
- **[QUICK_COMMANDS.md](QUICK_COMMANDS.md)**: Quick command reference for daily operations
- **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)**: Complete documentation navigation guide

### Feature Documentation
- **[ESCALATION_FEATURE.md](ESCALATION_FEATURE.md)**: Escalation feature details
- **[AUDIT_TRAIL_FEATURE.md](AUDIT_TRAIL_FEATURE.md)**: Audit trail/governance details
- **[PENDING_REVIEW_FEATURE.md](PENDING_REVIEW_FEATURE.md)**: Pending review and approval workflow details

### Testing & Reference
- **[TEST_CASES.md](TEST_CASES.md)**: Detailed test cases and verification procedures
- **[ARCHITECTURE.md](ARCHITECTURE.md)**: Complete technical architecture reference

### Security & Development
- **[SECURITY.md](SECURITY.md)**: Security guidelines, what to commit, pre-commit checklist

## Project Structure

### Backend (`ai-service/`)

```
ai-service/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── agents/
│   ├── invoicing_agent.py  # Invoice generation agent
│   └── fraud_agent.py      # Fraud detection agent
├── workflows/
│   └── invoice_flow.py    # LangGraph workflow orchestrator
├── schema/
│   └── invoice.py         # Pydantic models
├── data/
│   ├── invoices.json       # Mock historical invoices
│   └── events.json         # Mock billable events
└── service/
    └── logs.py             # JSON logging service
```

### Frontend (`frontend/`)

```
frontend/
├── app/
│   ├── page.tsx            # Home page (process invoices)
│   ├── dashboard/
│   │   └── page.tsx        # Invoice dashboard
│   ├── flagged/
│   │   └── page.tsx        # Flagged invoices page
│   ├── invoice/
│   │   └── [id]/
│   │       └── page.tsx   # Invoice detail page
│   └── api/
│       └── process-invoices/
│           └── route.ts   # API route proxy
└── lib/
    └── types.ts           # TypeScript types
```

## Tech Stack

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling

### Backend
- **FastAPI** - Python web framework
- **LangGraph** - AI workflow orchestration
- **LangChain** - LLM integration
- **Ollama** - Local LLM (Llama3) - No API keys required!
- **Pydantic** - Data validation

## Development

### Running Services Individually

**Terminal 1 (Ollama):**
```bash
ollama serve
```

**Terminal 2 (AI Service):**
```bash
cd ai-service
source venv/bin/activate
uvicorn main:app --reload
```

**Terminal 3 (Frontend):**
```bash
cd frontend
npm run dev
```

### Docker Development

```bash
# Start all services
docker-compose up

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up --build
```

### Adding New Events

Edit `ai-service/data/events.json` to add new billable events:

```json
{
  "id": "event-006",
  "customer": "Customer Name",
  "service": "Service Type",
  "description": "Service description",
  "quantity": 100,
  "unit_price": 10.0,
  "date": "2024-01-20",
  "metadata": {}
}
```

**For detailed workflow flow and data flow diagrams, see**: [ARCHITECTURE.md#data-flow](ARCHITECTURE.md#data-flow)

## Limitations

- Requires Ollama and Llama3 model (local setup, ~4.7GB download)
- No authentication/authorization
- Single-user processing (no multi-tenancy)
- JSON file storage (not production-ready database)
- Mock data only (no real event integration)
- Simple text search instead of embeddings (for POC simplicity)

## Future Enhancements

- Database integration (PostgreSQL/MongoDB)
- User authentication and authorization
- Real-time event streaming
- Batch invoice processing
- Advanced fraud detection models
- Invoice export (PDF, CSV)
- Email notifications
- Multi-tenant support

## Operations & Logs

For service management, log viewing, and debugging commands, see:
- **`OPERATIONS.md`** - Complete operations guide with all commands
- **`QUICK_COMMANDS.md`** - Quick command reference for daily operations

## Troubleshooting

### Docker Not Running
If you see "Cannot connect to Docker daemon" error:

**macOS**:
```bash
# Start Docker Desktop
open -a Docker

# Wait 30-60 seconds, then verify
docker info
```

**Quick Clean Restart**:
```bash
# Use the cleanup script
./docker_cleanup.sh

# Or manually:
docker-compose down
docker-compose up -d
```

See `DOCKER_TROUBLESHOOTING.md` for detailed troubleshooting.

### Ollama Connection Issues
- Ensure Ollama is running: `ollama list` or check `docker logs smart-invoice-ollama`
- Check Ollama is accessible: `curl http://localhost:11434/api/tags`
- Verify Llama3 is pulled: `ollama list | grep llama3` or `docker exec smart-invoice-ollama ollama list`
- In Docker, ensure OLLAMA_URL environment variable is set to `http://ollama:11434`

### Backend Not Starting
- Check Python version (3.11+)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check port 8000 is available
- Run verification: `cd ai-service && python verify_imports.py`

### IDE Import Warnings (Yellow Lines)
- This is normal if packages aren't installed locally
- Install dependencies: `pip install -r requirements.txt`
- Select correct Python interpreter in IDE (from venv folder)
- See `ai-service/setup_instructions.md` for detailed help
- Code will work fine in Docker even with yellow lines

### Frontend Not Connecting
- Verify backend is running on http://localhost:8000
- Check CORS settings in `main.py`
- Check browser console for errors

### Docker Issues
- Ensure Docker and Docker Compose are installed
- Check container logs: `docker-compose logs [service-name]`
- Rebuild containers: `docker-compose up --build`

## Before Committing

**Important:** Review the following before committing code:

1. **Check for Secrets**: Ensure no API keys, passwords, or tokens are in code
   - See [SECURITY.md](SECURITY.md) for complete checklist
   - Run: `grep -r "password\|secret\|api_key" --include="*.py" --include="*.ts" ai-service/ frontend/ | grep -v "venv\|node_modules"`

2. **Verify .gitignore**: Ensure sensitive files aren't tracked
   - Check: `git status` should not show `.env`, `node_modules/`, `venv/`, etc.

3. **No Large Files**: Don't commit dependencies or build artifacts
   - Dependencies: `node_modules/`, `venv/` are in `.gitignore`
   - Build artifacts: `.next/`, `dist/`, `build/` are ignored

4. **Code Quality**: 
   - Remove debug code and console.logs
   - Follow project style guidelines
   - Test your changes

**Full checklist**: See [SECURITY.md](SECURITY.md#pre-commit-checklist)
