# Audit Trail & Governance Feature

## Overview

The audit trail feature provides complete traceability and governance for invoice processing. It tracks all agent actions, workflow events, LLM calls, and system events with timestamps, correlation IDs, and detailed context.

## Features

### Backend
- **Enhanced Logging Service**: 
  - Correlation ID tracking for related events
  - Structured trace entries with timestamps
  - Invoice-specific trace retrieval
- **Agent Tracing**:
  - InvoicingAgent: Tracks start, LLM calls, success, errors
  - FraudAgent: Tracks start, LLM calls, analysis completion, errors
  - Processing time tracking for performance monitoring
- **Workflow Tracing**:
  - Workflow start/complete events
  - Node start/complete events (invoicing, fraud_detection, finalize)
  - Error tracking with correlation IDs
- **GET /api/invoices/{invoice_id}/trace**: Returns chronological audit trail

### Frontend
- **Audit Trail Button**: Toggle to show/hide audit trail on invoice detail page
- **Timeline Display**: 
  - Chronological list of all events
  - Color-coded by level (INFO, WARNING, ERROR)
  - Event icons for quick visual identification
  - Expandable event details
  - Correlation ID display
- **Event Information**:
  - Timestamp (formatted)
  - Event type (formatted for readability)
  - Level badge
  - Full event data (expandable JSON)

## How to Use

### View Audit Trail

1. Navigate to any invoice detail page (`/invoice/{invoice_id}`)
2. Click "Show Audit Trail" button
3. View chronological timeline of all events
4. Expand event details to see full context
5. Click "Hide Audit Trail" to collapse

## API Endpoint

### Get Invoice Trace
```bash
GET /api/invoices/{invoice_id}/trace
```

**Response:**
```json
{
  "invoice_id": "inv-abc123",
  "invoice_number": "INV-2024-001",
  "trace": [
    {
      "timestamp": "2024-01-15T10:00:00.123456",
      "level": "INFO",
      "event_type": "workflow_started",
      "correlation_id": "wf-abc12345",
      "data": {
        "event_id": "evt-001",
        "customer": "Acme Corp"
      }
    },
    {
      "timestamp": "2024-01-15T10:00:01.234567",
      "level": "INFO",
      "event_type": "invoicing_agent_start",
      "correlation_id": "wf-abc12345",
      "data": {
        "event_id": "evt-001",
        "customer": "Acme Corp"
      }
    },
    ...
  ],
  "event_count": 15
}
```

## Event Types Tracked

### Workflow Events
- `workflow_started`: Workflow execution begins
- `workflow_node_start`: Individual node starts
- `workflow_node_complete`: Individual node completes
- `workflow_completed`: Workflow finishes successfully
- `workflow_error`: Workflow error occurred

### Agent Events
- `invoicing_agent_start`: Invoicing agent begins
- `invoicing_agent_llm_call`: LLM call made
- `invoicing_agent_success`: Invoice generated successfully
- `invoicing_agent_error`: Invoicing error
- `fraud_agent_start`: Fraud agent begins
- `fraud_agent_llm_call`: LLM call made
- `fraud_analysis_completed`: Analysis completed
- `fraud_analysis_fallback`: Fallback analysis used
- `fraud_analysis_error`: Fraud analysis error

### System Events
- `invoice_created`: Invoice saved to database
- `invoice_escalated`: Invoice escalated for review
- `trace_error`: Error retrieving trace

## Governance Benefits

### 1. **Complete Traceability**
- Every action is logged with timestamp
- Correlation IDs link related events
- Full context preserved in event data

### 2. **Performance Monitoring**
- Processing times tracked
- LLM call durations measured
- Bottleneck identification

### 3. **Error Investigation**
- Error events with full context
- Stack traces and error messages
- Correlation to workflow execution

### 4. **Compliance & Auditing**
- Immutable audit log
- Complete action history
- User action tracking (escalations)

### 5. **Debugging & Troubleshooting**
- Step-by-step execution trace
- Agent decision points visible
- LLM input/output tracking

## Event Details

Each trace event includes:
- **Timestamp**: ISO 8601 format with microseconds
- **Level**: INFO, WARNING, or ERROR
- **Event Type**: Descriptive event name
- **Correlation ID**: Links related events in workflow
- **Data**: Context-specific information:
  - Agent names
  - Processing times
  - Invoice IDs/numbers
  - Error messages
  - LLM prompt lengths
  - Fraud scores
  - Decision outcomes

## UI Features

### Visual Indicators
- **Icons**: 
  - ▶️ Start events
  - ✅ Success/completion
  - ❌ Errors
  - 🤖 LLM calls
  - 🔄 Workflow events
  - 🔔 Escalations
  - 📝 General events

### Color Coding
- **Blue**: INFO level events
- **Yellow**: WARNING level events
- **Red**: ERROR level events

### Expandable Details
- Click "Details" to expand full event data
- JSON formatted for readability
- Full context for debugging

## Files Modified

### Backend
- `ai-service/service/logs.py`: Enhanced with trace functionality
- `ai-service/agents/invoicing_agent.py`: Added trace logging
- `ai-service/agents/fraud_agent.py`: Added trace logging
- `ai-service/workflows/invoice_flow.py`: Added workflow tracing
- `ai-service/main.py`: Added trace endpoint

### Frontend
- `frontend/lib/types.ts`: Added TraceEvent and InvoiceTrace interfaces
- `frontend/app/invoice/[id]/page.tsx`: Added audit trail UI

### Documentation
- `TEST_CASES.md`: Added TC-17 for audit trail
- `ARCHITECTURE.md`: Added audit trail checklist
- `PRE_DOCKER_CHECKLIST.md`: Added audit trail verification
- `README.md`: Added trace API documentation

## Test Cases

See `TEST_CASES.md`:
- **TC-17**: Invoice Audit Trail / Timeline

## Verification Checklist

- [ ] Trace endpoint returns events
- [ ] Events are in chronological order
- [ ] All workflow events captured
- [ ] All agent actions logged
- [ ] LLM calls tracked
- [ ] Processing times recorded
- [ ] Correlation IDs present
- [ ] Error events captured
- [ ] UI displays timeline correctly
- [ ] Event details expandable
- [ ] Timestamps accurate

## Governance Use Cases

1. **Compliance Audits**: Complete history of invoice processing
2. **Performance Analysis**: Identify slow operations
3. **Error Investigation**: Trace errors to root cause
4. **User Actions**: Track escalations and manual interventions
5. **LLM Monitoring**: Track AI model usage and responses
6. **Workflow Debugging**: Understand execution flow

---

**This feature provides enterprise-grade governance and traceability for AI-powered invoice processing.**

