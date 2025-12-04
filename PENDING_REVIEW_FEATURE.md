# Pending Review & Approval Feature

## Overview

The Pending Review feature enables managers to review and make decisions on invoices that have been flagged for manual review by the fraud detection system. Invoices with fraud scores between 0.4 and 0.7 are automatically set to "pending" status and require manager approval or denial.

This feature provides a complete workflow for handling invoices that fall in the medium-risk category, ensuring proper oversight while maintaining efficiency.

## Workflow

1. **Invoice Processing**: When an invoice is processed, if the fraud score is between 0.4-0.7, it's automatically set to "pending" status
2. **Manager Review**: Managers can view all pending invoices on the `/pending` page
3. **Decision Making**: Managers can approve or deny each invoice
4. **Status Update**: Approved invoices become "approved", denied invoices become "rejected"
5. **Audit Trail**: All actions are logged with timestamps and user information

## API Endpoints

### GET /api/invoices/pending/list

**Description**: Retrieves all invoices with status "pending" awaiting manager review.

**Response**:
```json
{
  "invoices": [
    {
      "id": "inv-pending-001",
      "invoice_number": "INV-2024-100",
      "status": "pending",
      "fraud_score": 0.55,
      "fraud_reasons": [
        "Invoice amount is moderately higher than typical customer invoices"
      ],
      "customer": "MidTech Solutions",
      "total": 131.79,
      ...
    }
  ]
}
```

### POST /api/invoices/{invoice_id}/approve

**Description**: Approves a pending invoice. Changes status to "approved" and records approval timestamp.

**Request**: No body required

**Response**:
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

**Error Responses**:
- `400 Bad Request`: Invoice status is not "pending"
- `404 Not Found`: Invoice not found

### POST /api/invoices/{invoice_id}/deny

**Description**: Denies/rejects a pending invoice. Changes status to "rejected" and records rejection timestamp and reason.

**Request Body** (optional):
```json
{
  "reason": "Amount exceeds budget limit"
}
```

**Response**:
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

**Error Responses**:
- `400 Bad Request`: Invoice status is not "pending"
- `404 Not Found`: Invoice not found

## UI Components

### 1. Pending Review Page (`/pending`)

- **Purpose**: Centralized view of all pending invoices
- **Features**:
  - Card-based layout showing invoice details
  - Invoice items breakdown
  - Fraud reasons display
  - Approve/Deny buttons for each invoice
  - "View Details" link to full invoice page
  - Empty state when no pending invoices

### 2. Invoice Detail Page (`/invoice/[id]`)

- **Approve/Deny Buttons**: 
  - Visible only when invoice status is "pending"
  - Green "Approve" button
  - Red "Deny" button
  - Buttons disabled during processing
  - Status updates immediately after action

### 3. Dashboard (`/dashboard`)

- **Pending Review Statistics Card**: 
  - Yellow card showing count of pending invoices
  - Updates in real-time
- **Pending Review Button**: 
  - Yellow button in header
  - Links to `/pending` page
  - Shows current pending count

## Seed Data

The system includes 4 sample pending invoices in `ai-service/data/invoices.json`:
- `inv-pending-001`: MidTech Solutions - $131.79 (fraud_score: 0.55)
- `inv-pending-002`: DataFlow Inc - $123.75 (fraud_score: 0.48)
- `inv-pending-003`: StartupXYZ - $330.00 (fraud_score: 0.62)
- `inv-pending-004`: Enterprise Corp - $3,850.00 (fraud_score: 0.45)

## Test Cases

See `TEST_CASES.md` for detailed test cases:
- **TC-18**: Get Pending Invoices
- **TC-19**: Approve Pending Invoice
- **TC-20**: Deny Pending Invoice
- **TC-21**: Pending Review Page (UI)

## Audit Trail

All approval and denial actions are logged with:
- Event type: `invoice_approved` or `invoice_denied`
- Timestamp
- Previous status
- New status
- Approver/Rejector information
- Rejection reason (if provided)

These events are visible in the invoice audit trail (`/api/invoices/{id}/trace`).

## Business Logic

### Status Transitions

| Current Status | Action | New Status | Notes |
|---------------|--------|------------|-------|
| pending | Approve | approved | Records `approved_at` and `approved_by` |
| pending | Deny | rejected | Records `rejected_at`, `rejected_by`, and optional `rejection_reason` |
| Any other | Approve/Deny | (unchanged) | Returns 400 error |

### Fraud Score Ranges

- **0.0 - 0.39**: Auto-approved (status: "approved")
- **0.4 - 0.69**: Requires review (status: "pending")
- **0.7 - 1.0**: High risk (status: "flagged")

## Integration Points

- **Workflow**: Invoices with fraud_score 0.4-0.7 are automatically set to "pending"
- **Dashboard**: Shows pending count and provides quick access
- **Audit Trail**: All actions are logged and traceable
- **Invoice Detail**: Approve/Deny available directly from detail page

## Future Enhancements

- Bulk approve/deny operations
- Approval workflows with multiple approvers
- Email notifications for pending invoices
- Approval history and comments
- Integration with budget systems for automatic denial rules

---

**Last Updated**: 2024-11-17

