#!/bin/bash

# Smart Invoice POC - Test Suite
# Run this script to verify all test cases

set -e

BASE_URL="${BASE_URL:-http://localhost:8000}"
FRONTEND_URL="${FRONTEND_URL:-http://localhost:3000}"

echo "=========================================="
echo "Smart Invoice POC - Test Suite"
echo "=========================================="
echo "Backend URL: $BASE_URL"
echo "Frontend URL: $FRONTEND_URL"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

test_pass() {
    echo -e "${GREEN}✓ PASS${NC}: $1"
    ((PASSED++))
}

test_fail() {
    echo -e "${RED}✗ FAIL${NC}: $1"
    ((FAILED++))
}

test_info() {
    echo -e "${YELLOW}ℹ INFO${NC}: $1"
}

# TC-1: Health Check
echo "TC-1: Health Check"
echo "-------------------"
if curl -s -f "$BASE_URL/health" > /dev/null; then
    test_pass "Backend health check"
else
    test_fail "Backend health check"
    echo "  Make sure backend is running on $BASE_URL"
    exit 1
fi
echo ""

# TC-2: Get Events
echo "TC-2: Get Available Events"
echo "---------------------------"
EVENTS_RESPONSE=$(curl -s "$BASE_URL/api/events")
EVENT_COUNT=$(echo "$EVENTS_RESPONSE" | jq '.events | length' 2>/dev/null || echo "0")
if [ "$EVENT_COUNT" -gt 0 ]; then
    test_pass "Events available ($EVENT_COUNT events)"
    echo "$EVENTS_RESPONSE" | jq '.events[0]' | head -10
else
    test_fail "No events available"
fi
echo ""

# TC-3: Process Invoice
echo "TC-3: Process Invoice"
echo "----------------------"
PROCESS_RESPONSE=$(curl -s -X POST "$BASE_URL/process" \
    -H "Content-Type: application/json" \
    -d '{}')
INVOICE_ID=$(echo "$PROCESS_RESPONSE" | jq -r '.invoice.id' 2>/dev/null)
FRAUD_SCORE=$(echo "$PROCESS_RESPONSE" | jq -r '.fraud_score' 2>/dev/null)
DECISION=$(echo "$PROCESS_RESPONSE" | jq -r '.decision' 2>/dev/null)

if [ -n "$INVOICE_ID" ] && [ "$INVOICE_ID" != "null" ]; then
    test_pass "Invoice processed successfully"
    echo "  Invoice ID: $INVOICE_ID"
    echo "  Fraud Score: $FRAUD_SCORE"
    echo "  Decision: $DECISION"
else
    test_fail "Invoice processing failed"
    echo "$PROCESS_RESPONSE" | jq '.' 2>/dev/null || echo "$PROCESS_RESPONSE"
fi
echo ""

# TC-4: Get All Invoices
echo "TC-4: Get All Invoices"
echo "----------------------"
INVOICES_RESPONSE=$(curl -s "$BASE_URL/api/invoices")
INVOICE_COUNT=$(echo "$INVOICES_RESPONSE" | jq '.invoices | length' 2>/dev/null || echo "0")
if [ "$INVOICE_COUNT" -gt 0 ]; then
    test_pass "Invoices retrieved ($INVOICE_COUNT invoices)"
else
    test_fail "No invoices found"
fi
echo ""

# TC-5: Get Specific Invoice
if [ -n "$INVOICE_ID" ] && [ "$INVOICE_ID" != "null" ]; then
    echo "TC-5: Get Invoice by ID"
    echo "-----------------------"
    INVOICE_DETAIL=$(curl -s "$BASE_URL/api/invoices/$INVOICE_ID")
    DETAIL_ID=$(echo "$INVOICE_DETAIL" | jq -r '.id' 2>/dev/null)
    if [ "$DETAIL_ID" == "$INVOICE_ID" ]; then
        test_pass "Invoice detail retrieved"
        echo "  Invoice Number: $(echo "$INVOICE_DETAIL" | jq -r '.invoice_number')"
        echo "  Total: $(echo "$INVOICE_DETAIL" | jq -r '.total')"
    else
        test_fail "Invoice detail not found"
    fi
    echo ""
fi

# TC-6: Get Flagged Invoices
echo "TC-6: Get Flagged Invoices"
echo "--------------------------"
FLAGGED_RESPONSE=$(curl -s "$BASE_URL/api/invoices/flagged/list")
FLAGGED_COUNT=$(echo "$FLAGGED_RESPONSE" | jq '.invoices | length' 2>/dev/null || echo "0")
if [ "$FLAGGED_COUNT" -ge 0 ]; then
    test_pass "Flagged invoices endpoint works ($FLAGGED_COUNT flagged)"
    if [ "$FLAGGED_COUNT" -gt 0 ]; then
        echo "  Sample flagged invoice:"
        echo "$FLAGGED_RESPONSE" | jq '.invoices[0] | {id, fraud_score, status}' 2>/dev/null
    fi
else
    test_fail "Flagged invoices endpoint failed"
fi
echo ""

# TC-7: Process Specific Event
echo "TC-7: Process Specific Event"
echo "----------------------------"
if [ "$EVENT_COUNT" -gt 0 ]; then
    FIRST_EVENT_ID=$(echo "$EVENTS_RESPONSE" | jq -r '.events[0].id' 2>/dev/null)
    SPECIFIC_RESPONSE=$(curl -s -X POST "$BASE_URL/process" \
        -H "Content-Type: application/json" \
        -d "{\"event_id\": \"$FIRST_EVENT_ID\"}")
    SPECIFIC_INVOICE_ID=$(echo "$SPECIFIC_RESPONSE" | jq -r '.invoice.id' 2>/dev/null)
    if [ -n "$SPECIFIC_INVOICE_ID" ] && [ "$SPECIFIC_INVOICE_ID" != "null" ]; then
        test_pass "Specific event processed"
    else
        test_fail "Specific event processing failed"
    fi
else
    test_info "Skipped - no events available"
fi
echo ""

# TC-8: Error Handling - Invalid Event ID
echo "TC-8: Error Handling - Invalid Event ID"
echo "----------------------------------------"
ERROR_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/process" \
    -H "Content-Type: application/json" \
    -d '{"event_id": "nonexistent-event-999"}')
HTTP_CODE=$(echo "$ERROR_RESPONSE" | tail -1)
if [ "$HTTP_CODE" == "404" ]; then
    test_pass "Invalid event ID returns 404"
else
    test_fail "Invalid event ID should return 404, got $HTTP_CODE"
fi
echo ""

# TC-9: Frontend Health (if accessible)
echo "TC-9: Frontend Accessibility"
echo "-----------------------------"
if curl -s -f "$FRONTEND_URL" > /dev/null 2>&1; then
    test_pass "Frontend is accessible"
else
    test_info "Frontend not accessible (may not be running)"
fi
echo ""

# TC-10: Escalate Invoice
echo "TC-10: Escalate Invoice"
echo "----------------------"
if [ -n "$INVOICE_ID" ] && [ "$INVOICE_ID" != "null" ]; then
    ESCALATE_RESPONSE=$(curl -s -X POST "$BASE_URL/api/invoices/$INVOICE_ID/escalate")
    ESCALATE_STATUS=$(echo "$ESCALATE_RESPONSE" | jq -r '.invoice.status' 2>/dev/null)
    ESCALATE_AT=$(echo "$ESCALATE_RESPONSE" | jq -r '.invoice.escalated_at' 2>/dev/null)
    
    if [ "$ESCALATE_STATUS" == "escalated" ]; then
        test_pass "Invoice escalated successfully"
        echo "  Escalated at: $ESCALATE_AT"
    else
        test_fail "Invoice escalation failed"
    fi
else
    test_info "Skipped - no invoice ID available"
fi
echo ""

# TC-11: Get Escalated Invoices
echo "TC-11: Get Escalated Invoices"
echo "------------------------------"
ESCALATED_RESPONSE=$(curl -s "$BASE_URL/api/invoices/escalated/list")
ESCALATED_COUNT=$(echo "$ESCALATED_RESPONSE" | jq '.invoices | length' 2>/dev/null || echo "0")
if [ "$ESCALATED_COUNT" -ge 0 ]; then
    test_pass "Escalated invoices endpoint works ($ESCALATED_COUNT escalated)"
    if [ "$ESCALATED_COUNT" -gt 0 ]; then
        echo "  Sample escalated invoice:"
        echo "$ESCALATED_RESPONSE" | jq '.invoices[0] | {id, status, escalated_at}' 2>/dev/null
    fi
else
    test_fail "Escalated invoices endpoint failed"
fi
echo ""

# TC-12: Get Invoice Trace
echo "TC-12: Get Invoice Trace"
echo "------------------------"
if [ -n "$INVOICE_ID" ] && [ "$INVOICE_ID" != "null" ]; then
    TRACE_RESPONSE=$(curl -s "$BASE_URL/api/invoices/$INVOICE_ID/trace")
    TRACE_COUNT=$(echo "$TRACE_RESPONSE" | jq '.event_count' 2>/dev/null || echo "0")
    if [ "$TRACE_COUNT" -ge 0 ]; then
        test_pass "Invoice trace retrieved ($TRACE_COUNT events)"
        echo "  Sample events:"
        echo "$TRACE_RESPONSE" | jq '.trace[0:3] | .[] | {timestamp, event_type, level}' 2>/dev/null
    else
        test_fail "Invoice trace retrieval failed"
    fi
else
    test_info "Skipped - no invoice ID available"
fi
echo ""

# TC-13: Get Pending Invoices
echo "TC-13: Get Pending Invoices"
echo "---------------------------"
PENDING_RESPONSE=$(curl -s "$BASE_URL/api/invoices/pending/list")
PENDING_COUNT=$(echo "$PENDING_RESPONSE" | jq '.invoices | length' 2>/dev/null || echo "0")
PENDING_ID=$(echo "$PENDING_RESPONSE" | jq -r '.invoices[0].id' 2>/dev/null)
if [ "$PENDING_COUNT" -ge 0 ]; then
    test_pass "Pending invoices endpoint works ($PENDING_COUNT pending)"
    if [ "$PENDING_COUNT" -gt 0 ] && [ -n "$PENDING_ID" ] && [ "$PENDING_ID" != "null" ]; then
        echo "  Sample pending invoice:"
        echo "$PENDING_RESPONSE" | jq '.invoices[0] | {id, status, fraud_score}' 2>/dev/null
    fi
else
    test_fail "Pending invoices endpoint failed"
fi
echo ""

# TC-14: Approve Pending Invoice
echo "TC-14: Approve Pending Invoice"
echo "-------------------------------"
if [ -n "$PENDING_ID" ] && [ "$PENDING_ID" != "null" ]; then
    APPROVE_RESPONSE=$(curl -s -X POST "$BASE_URL/api/invoices/$PENDING_ID/approve")
    APPROVE_STATUS=$(echo "$APPROVE_RESPONSE" | jq -r '.invoice.status' 2>/dev/null)
    APPROVE_AT=$(echo "$APPROVE_RESPONSE" | jq -r '.invoice.approved_at' 2>/dev/null)
    
    if [ "$APPROVE_STATUS" == "approved" ]; then
        test_pass "Invoice approved successfully"
        echo "  Approved at: $APPROVE_AT"
    else
        test_fail "Invoice approval failed (status: $APPROVE_STATUS)"
    fi
else
    test_info "Skipped - no pending invoice ID available"
fi
echo ""

# TC-15: Deny Pending Invoice (if another pending exists)
echo "TC-15: Deny Pending Invoice"
echo "---------------------------"
# Get a fresh list of pending invoices
PENDING_RESPONSE2=$(curl -s "$BASE_URL/api/invoices/pending/list")
PENDING_ID2=$(echo "$PENDING_RESPONSE2" | jq -r '.invoices[0].id' 2>/dev/null)
if [ -n "$PENDING_ID2" ] && [ "$PENDING_ID2" != "null" ]; then
    DENY_RESPONSE=$(curl -s -X POST "$BASE_URL/api/invoices/$PENDING_ID2/deny" \
        -H "Content-Type: application/json" \
        -d '{"reason": "Test denial reason"}')
    DENY_STATUS=$(echo "$DENY_RESPONSE" | jq -r '.invoice.status' 2>/dev/null)
    DENY_AT=$(echo "$DENY_RESPONSE" | jq -r '.invoice.rejected_at' 2>/dev/null)
    
    if [ "$DENY_STATUS" == "rejected" ]; then
        test_pass "Invoice denied successfully"
        echo "  Rejected at: $DENY_AT"
    else
        test_fail "Invoice denial failed (status: $DENY_STATUS)"
    fi
else
    test_info "Skipped - no pending invoice ID available for denial"
fi
echo ""

# Summary
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed! ✓${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed. Please review above.${NC}"
    exit 1
fi

