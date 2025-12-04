# Smart Invoice POC - AI Service

Python FastAPI backend service for intelligent invoice processing using LangGraph and Ollama (Llama3).

## Features

- **Invoice Generation**: Generate invoices from billable events using AI agents
- **Fraud Detection**: Analyze invoices for fraud indicators with risk scoring
- **LangGraph Workflow**: 3-node workflow (Invoicing → Fraud Detection → Decision)
- **JSON Storage**: Simple file-based persistence (`invoices.json`, `events.json`)
- **Audit Trail**: Complete traceability with correlation IDs
- **FastAPI**: Modern async Python web framework

## Prerequisites

- Python 3.10+
- Ollama installed and running (http://localhost:11434)
- Llama3 model pulled: `ollama pull llama3`

## Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start Ollama and pull model:**
   ```bash
   # Make sure Ollama is running
   ollama serve
   # In another terminal, pull the model
   ollama pull llama3
   ```

4. **Run the service:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

   Or use the Python script:
   ```bash
   python main.py
   ```

## Configuration

### Model Configuration

The AI service uses a centralized configuration file (`config.py`) for all model settings. This allows you to change the model in one place without modifying multiple files.

**To change the model:**

⚠️ **IMPORTANT: Models must be pulled manually before use!**
Ollama does NOT automatically download models. You must pull the model first, then update the config.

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
# Check if model is in the list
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
   # Or in docker-compose.yml:
   environment:
     - OLLAMA_MODEL=mistral
   ```

**Step 4: Restart the service** ⚠️ **REQUIRED**
```bash
docker-compose restart ai-service
# Or if running manually, restart uvicorn
```

⚠️ **IMPORTANT:** You MUST restart the service after changing the config. The workflow caches agents at startup, so changes won't take effect until restart. Without restarting, the service will continue using the old model configuration.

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

# For local setup, check logs in ai-service/logs/ directory
tail -f ai-service/logs/$(date +%Y-%m-%d).jsonl | grep "model"
```

**Available models:**
- `llama3` (default) - General purpose, good balance of speed and quality
- `llama3:8b` - Smaller, faster model
- `llama3:70b` - Larger, more capable model
- `mistral` - Alternative general-purpose model
- `codellama` - Code-focused model

**Other configurable parameters:**
- `LLM_TIMEOUT` - Timeout for LLM calls in seconds (default: 60)
- `LLM_TEMPERATURE` - Temperature for responses, lower = more deterministic (default: 0.1)
- `QUERY_SERVICE_TIMEOUT` - Timeout for query service (default: 120)
- `WORKFLOW_TIMEOUT` - Timeout for workflow service (default: 120)
- `OLLAMA_URL` - Ollama service URL (default: http://localhost:11434)

**Model-specific configurations:**
The `config.py` file includes a `MODEL_CONFIGS` dictionary with optimized settings for different models. You can add your own model configurations there.

See `config.py` for all available configuration options and detailed comments.

## API Endpoints

### Health Check
```
GET /health
```

### Process Invoice from Event
```
POST /process
Content-Type: application/json
Body: {
  "event_id": "event-001"  # Optional, uses first event if not provided
}
```

### Get All Invoices
```
GET /api/invoices
```

### Get Invoice by ID
```
GET /api/invoices/{invoice_id}
```

### Get Flagged Invoices
```
GET /api/invoices/flagged/list
```

### Get Escalated Invoices
```
GET /api/invoices/escalated/list
```

### Escalate Invoice
```
POST /api/invoices/{invoice_id}/escalate
```

### Get Invoice Audit Trail
```
GET /api/invoices/{invoice_id}/trace
```

### Get Billable Events
```
GET /api/events
```

### Get Workflow Graph Info
```
GET /api/workflow/graph
```

### Get Configuration
```
GET /api/config
```

Returns current AI service configuration including:
- `model`: Current model name (e.g., "llama3:8b")
- `ollama_url`: Ollama service URL
- `llm_timeout`: Timeout for LLM calls
- `llm_temperature`: Temperature for responses
- `model_config`: Model-specific configuration
- `description`: Model description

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

### Reset System (Cleanup + Seed)
```
POST /api/reset
```

Resets the system by clearing all invoices and creating fresh seed data covering all use cases. Perfect for starting fresh for POC demonstrations.

**Distribution:**
- 20 approved invoices (80% - low risk, auto-approved)
- 3 pending invoices (moderate risk, awaiting manager review)
- 2 flagged invoices (high risk, fraud detected)
- 1 escalated invoice (previously flagged, now escalated)
- 8 pod-specific test invoices (for Pod 1, 2, 7, 10)

**Total:** 34 invoices covering all 10 use cases (UC-1 through UC-10) plus pod-specific test data

**Example:**
```bash
curl -X POST http://localhost:8000/api/reset | jq
```

### Cleanup All Invoices
```
POST /api/reset/cleanup
```

Clears all invoices from the system. Keeps events.json intact. Useful for starting fresh before seeding demo data.

**Example:**
```bash
curl -X POST http://localhost:8000/api/reset/cleanup | jq
```

### Seed Demo Data
```
POST /api/reset/seed
```

Creates comprehensive seed data covering all use cases without clearing existing data. Use this if you want to add demo data to existing invoices.

**Example:**
```bash
curl -X POST http://localhost:8000/api/reset/seed | jq
```

## Architecture

- **main.py**: FastAPI application and route handlers
- **workflows/invoice_flow.py**: LangGraph workflow orchestrator (3-node workflow)
- **agents/invoicing_agent.py**: AI agent for invoice generation
- **agents/fraud_agent.py**: AI agent for fraud detection
- **schema/invoice.py**: Pydantic models for invoices and events
- **service/logs.py**: JSON logging service with audit trail support
- **data/invoices.json**: Persistent storage for all invoices
- **data/events.json**: Billable events (5 sample events)

## LangGraph Workflow

The invoice processing follows a 3-node workflow:

1. **Invoicing Node**: Generate invoice draft from billable event using InvoicingAgent
2. **Fraud Detection Node**: Analyze invoice for fraud indicators using FraudAgent
3. **Decision Node**: Make final decision (approved/flagged) based on fraud score

Each node logs its actions with correlation IDs for complete traceability.

## Data Storage

**Current Implementation**: JSON file-based storage
- **`data/invoices.json`**: All invoices stored in a single JSON array
  - Complete history maintained (no deletion)
  - Customer history retrieved by filtering: `[inv for inv in invoices if inv.get("customer") == customer_name]`
- **`data/events.json`**: Billable events (5 sample events)
- **`logs/YYYY-MM-DD.jsonl`**: Audit trail logs (JSONL format)

**Note**: ChromaDB is listed in `requirements.txt` and has a `VectorStore` class in `services/vector_store.py`, but it is **not currently used** in the main application flow. The main application uses JSON files for persistence.

## Development

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn main:app --reload

# Run tests (when available)
pytest
```

## Environment Variables

- `OLLAMA_URL`: Optional - Default: `http://localhost:11434` (use `http://ollama:11434` in Docker)
- `OLLAMA_MODEL`: Optional - Default: `llama3` (model name to use, overrides `config.py`)
- `LLM_TIMEOUT`: Optional - Default: `60` (timeout in seconds for LLM calls)
- `LLM_TEMPERATURE`: Optional - Default: `0.1` (temperature for LLM responses)
- `QUERY_SERVICE_TIMEOUT`: Optional - Default: `120` (timeout for query service)
- `WORKFLOW_TIMEOUT`: Optional - Default: `120` (timeout for workflow service)



