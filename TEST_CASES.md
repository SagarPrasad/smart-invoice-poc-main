# Test Cases - Detailed Documentation

This document provides detailed test cases for the Smart Invoice POC system.

## Test Environment Setup

### Prerequisites
- Docker and Docker Compose installed
- All services running: `docker-compose up -d`
- Ollama model pulled: `docker exec -it smart-invoice-ollama ollama pull llama3`
- Backend accessible at `http://localhost:8000`
- Frontend accessible at `http://localhost:3000`

### Running Tests

**Automated Test Suite**:
```bash
./test_suite.sh
```

**Manual Testing**: Follow individual test cases below

---

## Test Case 1: System Health Check

**Test ID**: TC-1  
**Priority**: Critical  
**Type**: Smoke Test

### Objective
Verify all services are running and accessible.

### Steps
1. Check backend health endpoint
2. Check frontend accessibility
3. Verify Ollama is running

### Test Commands
```bash
# Backend health
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000

# Ollama
docker exec smart-invoice-ollama ollama list
```

### Expected Results
- Backend returns: `{"status": "healthy"}`
- Frontend returns HTML (status 200)
- Ollama shows llama3 in model list

### Pass Criteria
- All three checks return success

---

## Test Case 2: Invoice Generation Flow

**Test ID**: TC-2  
**Priority**: Critical  
**Type**: Functional Test

### Objective
Verify complete invoice generation workflow from event to saved invoice.

### Steps
1. Send POST request to `/process`
2. Verify response contains valid invoice
3. Check invoice was saved to file
4. Verify log entry was created

### Test Command
```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}' | jq '.'
```

### Expected Response
```json
{
  "invoice": {
    "id": "inv-...",
    "invoice_number": "INV-2024-...",
    "vendor": "Cloud Services Inc",
    "customer": "...",
    "total": ...,
    "status": "approved" | "pending" | "flagged",
    "fraud_score": 0.0-1.0,
    "fraud_reasons": []
  },
  "fraud_score": 0.0-1.0,
  "fraud_reasons": [],
  "decision": "approved" | "pending" | "flagged",
  "error": null
}
```

### Verification
```bash
# Check invoice saved
cat ai-service/data/invoices.json | jq '.[-1]'

# Check log created
ls -la ai-service/logs/$(date +%Y-%m-%d).jsonl
```

### Pass Criteria
- Status code: 200
- Invoice has all required fields
- Invoice saved to file
- Log entry created
- Processing time < 60 seconds

---

## Test Case 3: Fraud Detection - High Risk Invoice

**Test ID**: TC-3  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify fraud detection correctly identifies high-risk invoices.

### Steps
1. Process event-003 (high amount: $50,000)
2. Verify fraud score >= 0.7
3. Verify status is "flagged"
4. Verify fraud reasons are provided

### Test Command
```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"event_id": "event-003"}' | jq '{fraud_score, decision, fraud_reasons}'
```

### Expected Response
```json
{
  "fraud_score": 0.7-1.0,
  "decision": "flagged",
  "fraud_reasons": [
    "Unusually high amount compared to historical invoices",
    ...
  ]
}
```

### Pass Criteria
- fraud_score >= 0.7
- decision == "flagged"
- At least one fraud reason provided

---

## Test Case 4: Fraud Detection - Low Risk Invoice

**Test ID**: TC-4  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify low-risk invoices are auto-approved.

### Steps
1. Process event-001 (normal amount: ~$40)
2. Verify fraud score < 0.4
3. Verify status is "approved"

### Test Command
```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"event_id": "event-001"}' | jq '{fraud_score, decision}'
```

### Expected Response
```json
{
  "fraud_score": 0.0-0.4,
  "decision": "approved"
}
```

### Pass Criteria
- fraud_score < 0.4
- decision == "approved"

---

## Test Case 5: Invoice Dashboard Display

**Test ID**: TC-5  
**Priority**: High  
**Type**: UI Test

### Objective
Verify dashboard displays all invoices correctly with statistics.

### Steps
1. Open `http://localhost:3000/dashboard`
2. Verify statistics cards are displayed at the top
3. Verify invoice table loads
4. Check all columns display correctly
5. Verify status badges show correct colors
6. Click "View Details" link
7. Process a new invoice and verify statistics update

### Expected Results

**Statistics Cards (at top of page):**
- **Total Invoices**: Shows total count of all invoices (blue card)
- **Auto-Approved**: Shows count of invoices with status "approved" (green card)
- **Flagged**: Shows count of invoices with status "flagged" (red card)
- **Pending Review**: Shows count of invoices with status "pending" (yellow card)
- Statistics cards are responsive (1 column mobile, 4 columns desktop)
- Counts match the actual invoice counts in the table

**Invoice Table:**
- Table displays with columns:
  - Invoice Number
  - Customer
  - Date
  - Total
  - Status (with color coding)
  - Fraud Score (with color coding)
  - Actions (View Details link)
- All invoices from API are visible
- Status badges:
  - Green for "approved"
  - Red for "flagged"
  - Yellow for "pending"
  - Gray for "draft"

### Pass Criteria
- Page loads without errors
- Statistics cards display correctly with accurate counts
- All invoices visible in table
- Status badges correct
- Links functional
- Statistics update when new invoices are processed

---

## Test Case 6: Flagged Invoices Page

**Test ID**: TC-6  
**Priority**: High  
**Type**: UI Test

### Objective
Verify flagged invoices page shows only high-risk invoices.

### Steps
1. Ensure at least one flagged invoice exists
2. Navigate to `http://localhost:3000/flagged`
3. Verify only flagged invoices are shown
4. Check fraud reasons are displayed
5. Verify fraud score is visible

### Expected Results
- Only invoices with status="flagged" are displayed
- Each invoice shows:
  - Fraud score (>= 70%)
  - Fraud reasons list
  - Total amount
  - Customer name
- "View Full Details" button works

### Verification
```bash
# Check API returns flagged invoices
curl http://localhost:8000/api/invoices/flagged/list | jq '.invoices[] | {id, fraud_score, status}'
```

### Pass Criteria
- Only flagged invoices shown
- Fraud information visible
- Navigation works

---

## Test Case 6.5: Escalate Invoice

**Test ID**: TC-6.5  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify invoice escalation functionality works correctly.

### Steps
1. Navigate to an invoice detail page (any invoice that is not already escalated)
2. Click "Escalate Invoice" button
3. Verify invoice status changes to "escalated"
4. Verify escalated badge appears on detail page
5. Check escalated timestamp is recorded
6. Navigate to dashboard and verify escalated count increases
7. Navigate to escalated invoices page and verify invoice appears

### Expected Results
- Escalate button is visible on invoice detail page (if status !== "escalated")
- Button shows loading state during escalation
- After escalation:
  - Invoice status changes to "escalated"
  - Purple "Invoice Escalated" badge appears
  - Escalated timestamp is displayed
  - Escalate button is hidden (already escalated)
- Dashboard escalated count increases
- Invoice appears in escalated invoices list

### Test Commands
```bash
# Escalate an invoice
curl -X POST http://localhost:8000/api/invoices/{invoice_id}/escalate

# Verify escalated status
curl http://localhost:8000/api/invoices/{invoice_id} | jq '.status'

# Get escalated invoices
curl http://localhost:8000/api/invoices/escalated/list | jq '.invoices[] | {id, status, escalated_at}'
```

### Pass Criteria
- Escalation endpoint returns success
- Invoice status is "escalated"
- Escalated timestamp is recorded
- UI updates correctly
- Escalated invoice appears in escalated list

---

## Test Case 7: Invoice Detail View

**Test ID**: TC-7  
**Priority**: High  
**Type**: UI Test

### Objective
Verify invoice detail page shows complete information.

### Steps
1. Get an invoice ID from dashboard
2. Navigate to `http://localhost:3000/invoice/{invoice_id}`
3. Verify all sections display:
   - Invoice header
   - Customer information
   - Line items table
   - Totals section
   - Fraud analysis (if applicable)
   - Escalate button (if not already escalated)
4. Test escalation functionality (if not escalated)

### Expected Results
- **Header Section**:
  - Invoice number
  - Vendor name
  - Status badge (with color coding including purple for escalated)
  
- **Escalated Badge** (if status === "escalated"):
  - Purple banner showing "Invoice Escalated"
  - Escalated timestamp displayed
  
- **Details Section**:
  - Customer name
  - Invoice date
  - Due date
  - Created timestamp
  
- **Items Table**:
  - Description
  - Quantity
  - Unit price
  - Total
  
- **Totals Section**:
  - Subtotal
  - Tax
  - Grand total
  
- **Fraud Section** (if fraud_score >= 0.4):
  - Risk score
  - Fraud reasons list

- **Action Buttons**:
  - "Escalate Invoice" button visible (if status !== "escalated")
  - Button disabled during escalation
  - Button hidden after escalation

### Pass Criteria
- All sections visible
- Data matches API response
- No missing fields
- Escalate button works correctly
- Escalated badge displays when escalated

---

## Test Case 8: Error Handling - No Events

**Test ID**: TC-8  
**Priority**: Medium  
**Type**: Error Handling Test

### Objective
Verify system handles missing events gracefully.

### Steps
1. Temporarily backup events.json
2. Remove or empty events.json
3. Send POST to `/process`
4. Restore events.json

### Test Command
```bash
# Backup
cp ai-service/data/events.json ai-service/data/events.json.bak

# Remove events
echo '[]' > ai-service/data/events.json

# Test
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}'

# Restore
mv ai-service/data/events.json.bak ai-service/data/events.json
```

### Expected Response
```json
{
  "detail": "No events available"
}
```
Status Code: 404

### Pass Criteria
- Returns 404 status
- Error message is clear
- No crash or exception

---

## Test Case 9: Error Handling - Invalid Event ID

**Test ID**: TC-9  
**Priority**: Medium  
**Type**: Error Handling Test

### Objective
Verify system handles invalid event IDs.

### Test Command
```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"event_id": "nonexistent-999"}' \
  -w "\nHTTP Status: %{http_code}\n"
```

### Expected Response
```json
{
  "detail": "Event nonexistent-999 not found"
}
```
Status Code: 404

### Pass Criteria
- Returns 404 status
- Error message includes event ID
- No crash

---

## Test Case 10: Data Persistence

**Test ID**: TC-10  
**Priority**: High  
**Type**: Integration Test

### Objective
Verify invoices persist after container restart.

### Steps
1. Process 3 invoices
2. Note invoice IDs
3. Stop containers: `docker-compose down`
4. Restart containers: `docker-compose up -d`
5. Verify invoices still exist

### Test Commands
```bash
# Before restart - get invoice count
BEFORE=$(curl -s http://localhost:8000/api/invoices | jq '.invoices | length')

# Restart
docker-compose down
docker-compose up -d
sleep 10

# After restart - get invoice count
AFTER=$(curl -s http://localhost:8000/api/invoices | jq '.invoices | length')

# Compare
echo "Before: $BEFORE, After: $AFTER"
```

### Expected Results
- BEFORE == AFTER
- All invoice IDs match
- Data intact

### Pass Criteria
- Invoice count unchanged
- All invoices accessible
- Data matches previous state

---

## Test Case 11: Workflow State Management

**Test ID**: TC-11  
**Priority**: High  
**Type**: Integration Test

### Objective
Verify LangGraph workflow maintains state correctly through all nodes.

### Steps
1. Process an invoice
2. Check logs for workflow events
3. Verify all nodes executed
4. Verify state transitions

### Verification
```bash
# Check workflow logs
cat ai-service/logs/$(date +%Y-%m-%d).jsonl | \
  jq 'select(.event_type | contains("workflow"))'
```

### Expected Log Events
- `workflow_completed` with:
  - invoice_number
  - decision
  - fraud_score

### Pass Criteria
- All three nodes executed
- State passed correctly
- Final state complete
- No state corruption

---

## Test Case 12: Ollama Connection Failure Handling

**Test ID**: TC-12  
**Priority**: Medium  
**Type**: Resilience Test

### Objective
Verify system handles Ollama unavailability gracefully.

### Steps
1. Stop Ollama: `docker stop smart-invoice-ollama`
2. Attempt to process invoice
3. Verify error handling
4. Restart Ollama: `docker start smart-invoice-ollama`

### Expected Behavior
- Connection attempt made
- Error logged
- User receives error message
- No crash

### Pass Criteria
- Error handled gracefully
- Error logged
- System remains stable

---

## Test Case 13: Concurrent Requests

**Test ID**: TC-13  
**Priority**: Low  
**Type**: Performance Test

### Objective
Verify system handles multiple concurrent requests.

### Steps
1. Send 3 simultaneous requests to `/process`
2. Verify all complete
3. Check response times

### Test Command
```bash
# Send 3 concurrent requests
for i in {1..3}; do
  curl -X POST http://localhost:8000/process \
    -H "Content-Type: application/json" \
    -d '{}' &
done
wait
```

### Expected Results
- All requests complete
- Each creates unique invoice
- Response times reasonable (< 60s each)

### Pass Criteria
- No request failures
- All invoices created
- No data corruption

---

## Test Case 14: Frontend-Backend Integration

**Test ID**: TC-14  
**Priority**: Critical  
**Type**: Integration Test

### Objective
Verify frontend successfully communicates with backend.

### Steps
1. Open browser to `http://localhost:3000`
2. Open browser DevTools (F12)
3. Click "Process Invoice"
4. Monitor network tab
5. Verify API call succeeds
6. Check for CORS errors

### Expected Results
- API call to `/api/process-invoices` succeeds
- Response received
- Invoice appears in result
- No CORS errors in console
- No network errors

### Pass Criteria
- API call successful
- No CORS errors
- Data displayed correctly
- No console errors

---

## Test Case 15: Invoice Status Transitions

**Test ID**: TC-15  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify invoice status is set correctly based on fraud score.

### Test Matrix

| Fraud Score | Expected Status | Expected Decision |
|------------|----------------|-------------------|
| 0.0 - 0.39 | approved | approved |
| 0.4 - 0.69 | pending | review |
| 0.7 - 1.0 | flagged | flagged |
| Error | rejected | error |

### Test Commands
```bash
# Test low risk (should be approved)
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"event_id": "event-001"}' | jq '{fraud_score, decision, invoice.status}'

# Test high risk (should be flagged)
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"event_id": "event-003"}' | jq '{fraud_score, decision, invoice.status}'
```

### Pass Criteria
- Status matches fraud score ranges
- Decision matches status
- All transitions work correctly

---

## Performance Benchmarks

### Expected Response Times

| Operation | Expected Time | Acceptable Range |
|-----------|--------------|------------------|
| Health Check | < 100ms | < 500ms |
| Get Invoices | < 200ms | < 1s |
| Process Invoice (first) | 10-30s | < 60s |
| Process Invoice (subsequent) | 3-10s | < 30s |
| Get Invoice Detail | < 200ms | < 1s |

### Load Testing

**Light Load** (1-5 concurrent users):
- All operations should complete successfully
- Response times within acceptable range

**Medium Load** (5-10 concurrent users):
- Some queuing may occur
- Ollama processes sequentially
- All requests should eventually complete

---

## Test Data

### Sample Events
Located in: `ai-service/data/events.json`

- **event-001**: Normal amount (~$40) - Should be approved
- **event-002**: Medium amount (~$150) - Should be approved/pending
- **event-003**: High amount ($50,000) - Should be flagged
- **event-004**: Medium-high amount (~$1,200) - May be pending
- **event-005**: Very small amount - Should be approved

### Sample Invoices
Located in: `ai-service/data/invoices.json`

Pre-populated with 4 sample invoices including:
- Approved invoices (low fraud score)
- Flagged invoice (high fraud score)

---

## Test Execution Log

### Running Full Test Suite

```bash
# Make script executable
chmod +x test_suite.sh

# Run all tests
./test_suite.sh

# Run with custom URLs
BASE_URL=http://localhost:8000 FRONTEND_URL=http://localhost:3000 ./test_suite.sh
```

### Expected Output
```
==========================================
Smart Invoice POC - Test Suite
==========================================
Backend URL: http://localhost:8000
Frontend URL: http://localhost:3000

TC-1: Health Check
-------------------
✓ PASS: Backend health check

TC-2: Get Available Events
---------------------------
✓ PASS: Events available (5 events)

...

==========================================
Test Summary
==========================================
Passed: 9
Failed: 0

All tests passed! ✓
```

---

## Troubleshooting Failed Tests

### Test Fails: Backend Not Accessible
- Check backend is running: `docker ps | grep ai-service`
- Check logs: `docker logs smart-invoice-ai`
- Verify port 8000 is not in use

### Test Fails: Invoice Processing Timeout
- Check Ollama is running: `docker ps | grep ollama`
- Verify model is pulled: `docker exec smart-invoice-ollama ollama list`
- Check Ollama logs: `docker logs smart-invoice-ollama`

### Test Fails: Frontend Not Accessible
- Check frontend is running: `docker ps | grep frontend`
- Check logs: `docker logs smart-invoice-frontend`
- Verify port 3000 is not in use

---

**Document Version**: 1.0  
## Test Case 16: Escalated Invoices Page

**Test ID**: TC-16  
**Priority**: Medium  
**Type**: UI Test

### Objective
Verify escalated invoices page displays all escalated invoices correctly.

### Steps
1. Ensure at least one escalated invoice exists (escalate an invoice first)
2. Navigate to `http://localhost:3000/escalated`
3. Verify only escalated invoices are shown
4. Check escalated timestamp is displayed
5. Verify fraud score is visible
6. Click "View Details" link

### Expected Results
- Only invoices with `status == "escalated"` are displayed
- Each invoice shows:
  - Invoice number
  - Customer name
  - Total amount
  - Escalated timestamp
  - Fraud score (if available)
- "View Details" links work
- Empty state message if no escalated invoices

### Verification
```bash
# Check API returns escalated invoices
curl http://localhost:8000/api/invoices/escalated/list | jq '.invoices[] | {id, status, escalated_at}'
```

### Pass Criteria
- Only escalated invoices shown
- Escalated timestamp visible
- Navigation works
- Empty state displays correctly when no escalated invoices

---

## Test Case 17: Invoice Audit Trail / Timeline

**Test ID**: TC-17  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify audit trail/timeline shows complete history of agent actions and events.

### Steps
1. Process an invoice (creates trace events)
2. Navigate to invoice detail page
3. Click "Show Audit Trail" button
4. Verify timeline displays all events
5. Check event details are visible
6. Verify chronological order

### Expected Results
- Audit trail button visible on detail page
- Timeline shows all events in chronological order:
  - Workflow started
  - Invoicing agent start
  - Invoicing agent LLM call
  - Invoicing agent success
  - Fraud agent start
  - Fraud agent LLM call
  - Fraud analysis completed
  - Workflow node completions
  - Workflow completed
  - Invoice created
  - Escalation events (if escalated)
- Each event shows:
  - Timestamp
  - Event type (formatted)
  - Level (INFO, WARNING, ERROR)
  - Event details (expandable)
  - Correlation ID (if available)
- Events color-coded by level

### Test Commands
```bash
# Get invoice trace
curl http://localhost:8000/api/invoices/{invoice_id}/trace | jq

# Verify trace structure
curl http://localhost:8000/api/invoices/{invoice_id}/trace | jq '.trace[] | {timestamp, event_type, level}'
```

### Pass Criteria
- Trace endpoint returns events
- Events are in chronological order
- All workflow and agent events are captured
- Event details are accessible
- UI displays timeline correctly

---

## Test Case 18: Get Pending Invoices

**Test ID**: TC-18  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify pending invoices endpoint returns all invoices awaiting manager review.

### Steps
1. Ensure there are invoices with status "pending" in the system
2. Call GET /api/invoices/pending/list
3. Verify response structure
4. Verify all returned invoices have status "pending"

### Test Commands
```bash
# Get pending invoices
curl http://localhost:8000/api/invoices/pending/list | jq

# Verify count
curl http://localhost:8000/api/invoices/pending/list | jq '.invoices | length'

# Verify all are pending
curl http://localhost:8000/api/invoices/pending/list | jq '.invoices[] | .status' | sort -u
```

### Expected Results
- Response contains `invoices` array
- All invoices in array have `status: "pending"`
- Each invoice has required fields (id, invoice_number, customer, total, fraud_score)
- Response time < 1 second

### Pass Criteria
- Endpoint returns 200 status
- All returned invoices have status "pending"
- Response structure is valid JSON
- No errors in response

---

## Test Case 19: Approve Pending Invoice

**Test ID**: TC-19  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify manager can approve a pending invoice, changing its status to "approved".

### Steps
1. Get a pending invoice ID
2. Call POST /api/invoices/{invoice_id}/approve
3. Verify invoice status changed to "approved"
4. Verify approval timestamp recorded
5. Verify invoice no longer appears in pending list
6. Verify audit log entry created

### Test Commands
```bash
# Get a pending invoice
PENDING_ID=$(curl -s http://localhost:8000/api/invoices/pending/list | jq -r '.invoices[0].id')

# Approve the invoice
curl -X POST http://localhost:8000/api/invoices/$PENDING_ID/approve | jq

# Verify status changed
curl http://localhost:8000/api/invoices/$PENDING_ID | jq '{id, status, approved_at, approved_by}'

# Verify removed from pending list
curl http://localhost:8000/api/invoices/pending/list | jq '.invoices[] | select(.id == "'$PENDING_ID'")'
```

### Expected Results
- Approval endpoint returns success message
- Invoice status changes from "pending" to "approved"
- `approved_at` timestamp is recorded
- `approved_by` field is set (e.g., "manager")
- Invoice removed from pending list
- Audit log entry created with event_type "invoice_approved"

### Pass Criteria
- Status code: 200
- Invoice status is "approved"
- Approval timestamp recorded
- Invoice no longer in pending list
- Audit log entry exists

### Error Cases
- **TC-19.1**: Try to approve non-pending invoice → Should return 400 error
- **TC-19.2**: Try to approve non-existent invoice → Should return 404 error

---

## Test Case 20: Deny Pending Invoice

**Test ID**: TC-20  
**Priority**: High  
**Type**: Functional Test

### Objective
Verify manager can deny a pending invoice, changing its status to "rejected".

### Steps
1. Get a pending invoice ID
2. Call POST /api/invoices/{invoice_id}/deny with optional reason
3. Verify invoice status changed to "rejected"
4. Verify rejection timestamp recorded
5. Verify rejection reason saved (if provided)
6. Verify invoice no longer appears in pending list
7. Verify audit log entry created

### Test Commands
```bash
# Get a pending invoice
PENDING_ID=$(curl -s http://localhost:8000/api/invoices/pending/list | jq -r '.invoices[0].id')

# Deny the invoice with reason
curl -X POST http://localhost:8000/api/invoices/$PENDING_ID/deny \
  -H "Content-Type: application/json" \
  -d '{"reason": "Amount exceeds budget limit"}' | jq

# Verify status changed
curl http://localhost:8000/api/invoices/$PENDING_ID | jq '{id, status, rejected_at, rejected_by, rejection_reason}'

# Verify removed from pending list
curl http://localhost:8000/api/invoices/pending/list | jq '.invoices[] | select(.id == "'$PENDING_ID'")'
```

### Expected Results
- Denial endpoint returns success message
- Invoice status changes from "pending" to "rejected"
- `rejected_at` timestamp is recorded
- `rejected_by` field is set (e.g., "manager")
- `rejection_reason` is saved if provided
- Invoice removed from pending list
- Audit log entry created with event_type "invoice_denied"

### Pass Criteria
- Status code: 200
- Invoice status is "rejected"
- Rejection timestamp recorded
- Rejection reason saved (if provided)
- Invoice no longer in pending list
- Audit log entry exists

### Error Cases
- **TC-20.1**: Try to deny non-pending invoice → Should return 400 error
- **TC-20.2**: Try to deny non-existent invoice → Should return 404 error

---

## Test Case 21: Pending Review Page (UI)

**Test ID**: TC-21  
**Priority**: High  
**Type**: UI Test

### Objective
Verify pending review page displays pending invoices and allows approve/deny actions.

### Steps
1. Navigate to `/pending` page
2. Verify pending invoices are displayed
3. Verify invoice details are shown (items, totals, fraud reasons)
4. Click "Approve" button on an invoice
5. Verify invoice status updates
6. Click "Deny" button on another invoice
7. Verify invoice status updates
8. Verify empty state when no pending invoices

### Expected Results
- Page loads without errors
- All pending invoices displayed in cards
- Each invoice shows:
  - Invoice number
  - Customer name
  - Total amount
  - Fraud score
  - Invoice items
  - Fraud reasons (if any)
- "Approve" button (green) visible for each invoice
- "Deny" button (red) visible for each invoice
- "View Details" link navigates to invoice detail page
- After approval: invoice removed from list, status changes
- After denial: invoice removed from list, status changes
- Empty state message when no pending invoices

### Pass Criteria
- Page loads successfully
- All pending invoices visible
- Approve/Deny buttons functional
- Status updates correctly
- UI updates after actions

---

**Last Updated**: 2024-11-17

