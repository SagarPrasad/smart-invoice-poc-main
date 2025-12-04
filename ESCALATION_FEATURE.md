# Invoice Escalation Feature

## Overview

The escalation feature allows users to manually escalate invoices for review. When escalated, invoices are tagged with an "escalated" status and tracked separately.

## Features

### Backend
- **POST /api/invoices/{invoice_id}/escalate**: Escalate an invoice
- **GET /api/invoices/escalated/list**: Get all escalated invoices
- **Invoice Status**: New "escalated" status added to InvoiceStatus enum
- **Escalation Tracking**: Records `escalated_at` timestamp and `escalated` flag

### Frontend
- **Escalate Button**: Visible on invoice detail page (if not already escalated)
- **Escalated Badge**: Purple banner showing escalation status and timestamp
- **Escalated Invoices Page**: `/escalated` page showing all escalated invoices
- **Dashboard Statistics**: Escalated count card in dashboard
- **Status Color Coding**: Purple badge for escalated status

## How to Use

### Escalate an Invoice

1. Navigate to any invoice detail page (`/invoice/{invoice_id}`)
2. Click the "Escalate Invoice" button (purple button at bottom)
3. Invoice status changes to "escalated"
4. Escalated badge appears with timestamp
5. Button disappears (already escalated)

### View Escalated Invoices

1. Navigate to `/escalated` page
2. Or click "View Escalated" button on dashboard
3. See all escalated invoices with escalation timestamps

## API Endpoints

### Escalate Invoice
```bash
POST /api/invoices/{invoice_id}/escalate
```

**Response:**
```json
{
  "message": "Invoice escalated successfully",
  "invoice": {
    "id": "inv-abc123",
    "status": "escalated",
    "escalated_at": "2024-01-15T10:30:00",
    "escalated": true,
    ...
  }
}
```

### Get Escalated Invoices
```bash
GET /api/invoices/escalated/list
```

**Response:**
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

## UI Changes

### Invoice Detail Page
- **Escalate Button**: Purple button with warning icon
- **Escalated Badge**: Purple banner when escalated
- **Button State**: Hidden when already escalated

### Dashboard
- **Escalated Card**: New purple statistics card
- **Escalated Count**: Shows number of escalated invoices
- **View Escalated Link**: Button to navigate to escalated page

### Escalated Invoices Page
- **New Page**: `/escalated` route
- **Table View**: Shows escalated invoices with timestamps
- **Empty State**: Message when no escalated invoices

## Status Flow

```
approved/pending/flagged → [Escalate] → escalated
```

Once escalated, the invoice cannot be escalated again (button hidden).

## Test Cases

See `TEST_CASES.md`:
- **TC-6.5**: Escalate Invoice
- **TC-16**: Escalated Invoices Page

## Verification Checklist

- [ ] Escalate button visible on detail page (non-escalated invoices)
- [ ] Escalate button works and changes status
- [ ] Escalated badge appears after escalation
- [ ] Escalated timestamp recorded
- [ ] Dashboard escalated count updates
- [ ] Escalated invoice appears in escalated list
- [ ] Escalated status persists after refresh
- [ ] Button hidden for already escalated invoices

## Files Modified

### Backend
- `ai-service/schema/invoice.py`: Added ESCALATED status
- `ai-service/main.py`: Added escalate endpoint and update_invoice function

### Frontend
- `frontend/lib/types.ts`: Added escalated fields
- `frontend/app/invoice/[id]/page.tsx`: Added escalate button and badge
- `frontend/app/dashboard/page.tsx`: Added escalated statistics card
- `frontend/app/escalated/page.tsx`: New escalated invoices page

### Documentation
- `TEST_CASES.md`: Added escalation test cases
- `ARCHITECTURE.md`: Added escalation use case and sequence diagram
- `PRE_DOCKER_CHECKLIST.md`: Added escalation verification
- `OPERATIONS.md`: Added escalation API commands
- `README.md`: Added escalation API documentation

