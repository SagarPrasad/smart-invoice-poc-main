from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import os
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

from workflows.invoice_flow import InvoiceWorkflow
from schema.invoice import Invoice, InvoiceStatus
from service.logs import log_event, get_invoice_trace
from config import MODEL_NAME, OLLAMA_URL, LLM_TIMEOUT, LLM_TEMPERATURE, get_model_config

load_dotenv()

app = FastAPI(title="Smart Invoice POC API", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize workflow (lazy initialization to avoid connection issues)
# The workflow will be created on first use
_workflow = None

def get_workflow():
    """Get or create the workflow instance."""
    global _workflow
    if _workflow is None:
        _workflow = InvoiceWorkflow()
    return _workflow

# Data paths
DATA_DIR = Path(__file__).parent / "data"
INVOICES_FILE = DATA_DIR / "invoices.json"
EVENTS_FILE = DATA_DIR / "events.json"


def load_invoices() -> List[dict]:
    """Load invoices from JSON file."""
    if not INVOICES_FILE.exists():
        return []
    with open(INVOICES_FILE, "r") as f:
        return json.load(f)


def save_invoice(invoice: dict):
    """Save invoice to JSON file."""
    invoices = load_invoices()
    invoices.append(invoice)
    with open(INVOICES_FILE, "w") as f:
        json.dump(invoices, f, indent=2, default=str)


def update_invoice(invoice_id: str, updates: dict):
    """Update an existing invoice in JSON file."""
    invoices = load_invoices()
    invoice_found = False
    for i, inv in enumerate(invoices):
        if inv.get("id") == invoice_id:
            invoices[i] = {**inv, **updates}
            invoice_found = True
            break
    
    if not invoice_found:
        raise ValueError(f"Invoice {invoice_id} not found")
    
    with open(INVOICES_FILE, "w") as f:
        json.dump(invoices, f, indent=2, default=str)
    
    return invoices[i]


def load_events() -> List[dict]:
    """Load events from JSON file."""
    if not EVENTS_FILE.exists():
        return []
    with open(EVENTS_FILE, "r") as f:
        return json.load(f)


def clear_all_invoices() -> int:
    """Clear all invoices from the system. Returns count of deleted invoices."""
    invoices = load_invoices()
    count = len(invoices)
    # Write empty array to file
    with open(INVOICES_FILE, "w") as f:
        json.dump([], f, indent=2)
    log_event("invoices_cleared", {"count": count})
    return count


def create_seed_data() -> List[dict]:
    """
    Create comprehensive seed data covering all use cases.
    Distribution: ~80% approved, ~20% flagged/escalated, plus pending invoices for review workflow.
    Includes test data for all 10 pod patterns.
    """
    now = datetime.now()
    seed_invoices = []
    
    # Helper to generate invoice
    def create_invoice(inv_id, inv_num, customer, vendor, date_offset, items, status, fraud_score, fraud_reasons=None, **extra):
        invoice = {
            "id": inv_id,
            "invoice_number": inv_num,
            "vendor": vendor,
            "customer": customer,
            "date": (now.replace(day=1) - timedelta(days=date_offset)).strftime("%Y-%m-%d"),
            "due_date": (now.replace(day=1) - timedelta(days=date_offset-30)).strftime("%Y-%m-%d"),
            "items": items,
            "subtotal": sum(item["total"] for item in items),
            "tax": round(sum(item["total"] for item in items) * 0.1, 2),
            "total": round(sum(item["total"] for item in items) * 1.1, 2),
            "status": status,
            "created_at": (now - timedelta(days=date_offset)).isoformat(),
            "fraud_score": fraud_score,
            "fraud_reasons": fraud_reasons or []
        }
        invoice.update(extra)
        return invoice
    
    # 20 APPROVED INVOICES (80% of total) - Low risk, auto-approved
    approved_customers = ["Acme Corp", "TechStart Inc", "Global Solutions", "StartupXYZ", "Enterprise Ltd", 
                         "CloudFirst Inc", "DataDriven Co", "Innovation Labs", "ScaleUp Corp", "GrowthTech"]
    
    for i in range(20):
        customer = approved_customers[i % len(approved_customers)]
        seed_invoices.append(create_invoice(
            inv_id=f"seed-approved-{i+1:02d}",
            inv_num=f"INV-2024-{1000+i+1}",
            customer=customer,
            vendor="Cloud Services Inc",
            date_offset=30 + i * 2,
            items=[{
                "description": f"Cloud Hosting - Standard Plan",
                "quantity": 100 + i * 10,
                "unit_price": 0.05 + (i % 5) * 0.01,
                "total": round((100 + i * 10) * (0.05 + (i % 5) * 0.01), 2)
            }],
            status="approved",
            fraud_score=round(0.1 + (i % 3) * 0.08, 2),  # 0.1 to 0.34
            fraud_reasons=[]
        ))
    
    # 3 PENDING INVOICES - Moderate risk, awaiting manager review (for UC-8, UC-9, UC-10)
    pending_scenarios = [
        {
            "customer": "NewCustomer Inc",
            "items": [{"description": "Premium Support Package", "quantity": 50, "unit_price": 200.0, "total": 10000.0}],
            "fraud_score": 0.55,
            "fraud_reasons": ["New customer with no payment history", "Amount higher than typical first invoice"]
        },
        {
            "customer": "Acme Corp",
            "items": [{"description": "Enterprise Cloud Hosting", "quantity": 1000, "unit_price": 0.15, "total": 15000.0}],
            "fraud_score": 0.65,
            "fraud_reasons": ["Amount 3x higher than historical average", "Unusual service type for this customer"]
        },
        {
            "customer": "TechStart Inc",
            "items": [{"description": "Custom Development Services", "quantity": 80, "unit_price": 150.0, "total": 12000.0}],
            "fraud_score": 0.60,
            "fraud_reasons": ["Round number amount", "Service type not typically used by this customer"]
        }
    ]
    
    for i, scenario in enumerate(pending_scenarios):
        seed_invoices.append(create_invoice(
            inv_id=f"seed-pending-{i+1:02d}",
            inv_num=f"INV-2024-{2000+i+1}",
            customer=scenario["customer"],
            vendor="Cloud Services Inc",
            date_offset=10 + i * 3,
            items=scenario["items"],
            status="pending",
            fraud_score=scenario["fraud_score"],
            fraud_reasons=scenario["fraud_reasons"]
        ))
    
    # 2 FLAGGED INVOICES - High risk, fraud detected (for UC-3)
    flagged_scenarios = [
        {
            "customer": "Suspicious Co",
            "items": [{"description": "Premium Support - Unlimited", "quantity": 100, "unit_price": 500.0, "total": 50000.0}],
            "fraud_score": 0.85,
            "fraud_reasons": [
                "Unusually high amount compared to historical invoices",
                "Unit price significantly higher than typical rates",
                "Customer has no previous payment history",
                "Round number amount (50000.00)"
            ]
        },
        {
            "customer": "Unknown Corp",
            "items": [{"description": "Enterprise License - Annual", "quantity": 1, "unit_price": 100000.0, "total": 100000.0}],
            "fraud_score": 0.92,
            "fraud_reasons": [
                "Extremely high amount (100000.00)",
                "New customer with no history",
                "Suspicious unit price",
                "Round number amount"
            ]
        }
    ]
    
    for i, scenario in enumerate(flagged_scenarios):
        seed_invoices.append(create_invoice(
            inv_id=f"seed-flagged-{i+1:02d}",
            inv_num=f"INV-2024-{3000+i+1}",
            customer=scenario["customer"],
            vendor="Cloud Services Inc",
            date_offset=5 + i * 2,
            items=scenario["items"],
            status="flagged",
            fraud_score=scenario["fraud_score"],
            fraud_reasons=scenario["fraud_reasons"]
        ))
    
    # 1 ESCALATED INVOICE - Previously flagged, now escalated (for UC-5, UC-6)
    escalated_time = (now - timedelta(days=2)).isoformat()
    seed_invoices.append(create_invoice(
        inv_id="seed-escalated-01",
        inv_num="INV-2024-4001",
        customer="Acme Corp",
        vendor="Cloud Services Inc",
        date_offset=3,
        items=[{"description": "Enterprise Cloud Infrastructure", "quantity": 500, "unit_price": 150.0, "total": 75000.0}],
        status="escalated",
        fraud_score=0.75,
        fraud_reasons=[
            "Amount 5x higher than historical average",
            "Unusual service type",
            "Requires manual review"
        ],
        escalated_at=escalated_time,
        escalated=True
    ))
    
    # ===== POD-SPECIFIC TEST DATA =====
    
    # POD 1 (Compliance): Invoice with incorrect tax calculation
    # Use Case 1: Incorrect tax → Rules catch it
    subtotal_pod1 = 1000.0
    incorrect_tax = round(subtotal_pod1 * 0.05, 2)  # 5% instead of 10%
    seed_invoices.append(create_invoice(
        inv_id="pod1-tax-error-01",
        inv_num="INV-2024-5001",
        customer="ComplianceTest Corp",
        vendor="Cloud Services Inc",
        date_offset=7,
        items=[{"description": "Standard Cloud Service", "quantity": 100, "unit_price": 10.0, "total": subtotal_pod1}],
        status="pending",
        fraud_score=0.2,
        tax=incorrect_tax,  # Override: incorrect tax (5% instead of 10%)
        total=subtotal_pod1 + incorrect_tax  # Override: total with incorrect tax
    ))
    
    # POD 1 (Compliance): Invoice with regulatory violation
    # Use Case 2: Regulatory violation → LLM catches it
    seed_invoices.append(create_invoice(
        inv_id="pod1-regulatory-01",
        inv_num="INV-2024-5002",
        customer="RegulatoryTest Inc",
        vendor="Cloud Services Inc",
        date_offset=8,
        items=[{"description": "Financial Data Processing Service - Requires SOX Compliance", "quantity": 1, "unit_price": 5000.0, "total": 5000.0}],
        status="pending",
        fraud_score=0.3,
        # Missing compliance_required field or service type that needs special handling
        # LLM should detect this as regulatory violation
    ))
    
    # POD 2 (Validation): Invoice missing required field
    # Use Case 1: Missing field → Rules catch it instantly
    # Note: This will be created with missing invoice_number to test validation
    seed_invoices.append({
        "id": "pod2-missing-field-01",
        # "invoice_number": "MISSING",  # Intentionally missing
        "customer": "ValidationTest Corp",
        "vendor": "Cloud Services Inc",
        "date": (now.replace(day=1) - timedelta(days=9)).strftime("%Y-%m-%d"),
        "due_date": (now.replace(day=1) - timedelta(days=9-30)).strftime("%Y-%m-%d"),
        "items": [{"description": "Test Service", "quantity": 10, "unit_price": 50.0, "total": 500.0}],
        "subtotal": 500.0,
        "tax": 50.0,
        "total": 550.0,
        "status": "pending",
        "created_at": (now - timedelta(days=9)).isoformat(),
        "fraud_score": 0.15,
        "fraud_reasons": []
    })
    
    # POD 2 (Validation): Invoice with invalid amount
    # Use Case 2: Invalid amount → Rules catch it instantly
    seed_invoices.append(create_invoice(
        inv_id="pod2-invalid-amount-01",
        inv_num="INV-2024-6002",
        customer="ValidationTest Corp",
        vendor="Cloud Services Inc",
        date_offset=10,
        items=[{"description": "Test Service", "quantity": -10, "unit_price": 50.0, "total": -500.0}],  # Negative quantity/amount
        status="pending",
        fraud_score=0.15,
        subtotal=-500.0,  # Override: negative subtotal
        tax=-50.0,  # Override: negative tax
        total=-550.0  # Override: negative total
    ))
    
    # POD 7 (Tool Use): Invoice with tax ID for verification
    # Use Case 1: Verify tax ID → Tool called, result used
    seed_invoices.append(create_invoice(
        inv_id="pod7-tax-id-01",
        inv_num="INV-2024-7001",
        customer="ToolTest Corp",
        vendor="Cloud Services Inc",
        date_offset=11,
        items=[{"description": "Enterprise Service", "quantity": 100, "unit_price": 100.0, "total": 10000.0}],
        status="pending",
        fraud_score=0.25,
        customer_tax_id="TAX-12345-67890"  # For tax ID verification tool
    ))
    
    # POD 7 (Tool Use): Invoice with foreign currency
    # Use Case 2: Get exchange rate → Tool called, amount converted
    seed_invoices.append(create_invoice(
        inv_id="pod7-currency-01",
        inv_num="INV-2024-7002",
        customer="International Corp",
        vendor="Cloud Services Inc",
        date_offset=12,
        items=[{"description": "Global Service", "quantity": 50, "unit_price": 200.0, "total": 10000.0}],
        status="pending",
        fraud_score=0.25,
        currency="EUR",  # Foreign currency for exchange rate tool
        original_amount=10000.0  # Original amount in EUR
    ))
    
    # POD 10 (Interpretation + Enforcement): Ambiguous line item descriptions
    # Use Case 1: Process ambiguous line item → LLM interprets, rules enforce
    seed_invoices.append(create_invoice(
        inv_id="pod10-ambiguous-01",
        inv_num="INV-2024-8001",
        customer="InterpretationTest Corp",
        vendor="Cloud Services Inc",
        date_offset=13,
        items=[{"description": "Cloud hosting service - $5000 total for 3 months", "quantity": 1, "unit_price": 0, "total": 0}],  # Ambiguous: needs interpretation
        status="pending",
        fraud_score=0.2,
        # Note: LLM needs to interpret "Cloud hosting service - $5000 total for 3 months"
        # and extract: category="service", amount=5000, description="Cloud hosting"
    ))
    
    # POD 10 (Interpretation + Enforcement): Different format line item
    # Use Case 2: Process different format → LLM handles it, same rules apply
    seed_invoices.append(create_invoice(
        inv_id="pod10-format-01",
        inv_num="INV-2024-8002",
        customer="FormatTest Inc",
        vendor="Cloud Services Inc",
        date_offset=14,
        items=[{"description": "Product: Software License, Amount: $2000, Duration: Annual", "quantity": 1, "unit_price": 0, "total": 0}],  # Different format
        status="pending",
        fraud_score=0.2,
        # Note: LLM needs to interpret "Product: Software License, Amount: $2000, Duration: Annual"
        # and extract: category="product", amount=2000, description="Software License"
    ))
    
    # Save all seed invoices
    with open(INVOICES_FILE, "w") as f:
        json.dump(seed_invoices, f, indent=2, default=str)
    
    log_event("seed_data_created", {
        "total_invoices": len(seed_invoices),
        "approved": len([inv for inv in seed_invoices if inv["status"] == "approved"]),
        "pending": len([inv for inv in seed_invoices if inv["status"] == "pending"]),
        "flagged": len([inv for inv in seed_invoices if inv["status"] == "flagged"]),
        "escalated": len([inv for inv in seed_invoices if inv["status"] == "escalated"]),
        "pod_test_data": {
            "pod1_compliance": 2,
            "pod2_validation": 2,
            "pod7_tool_use": 2,
            "pod10_interpretation": 2
        }
    })
    
    return seed_invoices


class ProcessInvoiceRequest(BaseModel):
    event_id: Optional[str] = None


class ProcessInvoiceResponse(BaseModel):
    invoice: dict
    fraud_score: float
    fraud_reasons: List[str]
    decision: str
    error: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "Smart Invoice POC API", "version": "2.0.0", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/api/config")
async def get_config():
    """
    Get current AI service configuration, including model name and LLM parameters.
    Useful for verifying which model is currently being used.
    """
    model_config = get_model_config()
    return {
        "model": MODEL_NAME,
        "ollama_url": OLLAMA_URL,
        "llm_timeout": LLM_TIMEOUT,
        "llm_temperature": LLM_TEMPERATURE,
        "model_config": model_config,
        "description": model_config.get("description", "Custom model")
    }


@app.post("/process", response_model=ProcessInvoiceResponse)
async def process_invoice(request: ProcessInvoiceRequest):
    """
    Process an invoice from a billable event.
    If event_id is provided, uses that event. Otherwise, uses the first available event.
    """
    try:
        events = load_events()
        if not events:
            raise HTTPException(status_code=404, detail="No events available")
        
        # Get event
        if request.event_id:
            event = next((e for e in events if e.get("id") == request.event_id), None)
            if not event:
                raise HTTPException(status_code=404, detail=f"Event {request.event_id} not found")
        else:
            event = events[0]  # Use first event if none specified
        
        # Get customer history
        invoices = load_invoices()
        customer_history = [inv for inv in invoices if inv.get("customer") == event.get("customer")]
        
        # Run workflow
        result = get_workflow().run(event, customer_history)
        
        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])
        
        # Save invoice
        if result.get("invoice"):
            # Generate ID if not present
            if not result["invoice"].get("id"):
                result["invoice"]["id"] = f"inv-{uuid.uuid4().hex[:8]}"
            
            invoice_id = result["invoice"]["id"]
            invoice_number = result["invoice"].get("invoice_number")
            
            # Log invoice creation
            log_event("invoice_created", {
                "invoice_id": invoice_id,
                "invoice_number": invoice_number,
                "customer": result["invoice"].get("customer"),
                "status": result["invoice"].get("status"),
                "fraud_score": result.get("fraud_score"),
                "decision": result.get("decision")
            })
            
            save_invoice(result["invoice"])
        
        return ProcessInvoiceResponse(
            invoice=result["invoice"],
            fraud_score=result["fraud_score"],
            fraud_reasons=result["fraud_reasons"],
            decision=result["decision"],
            error=result.get("error")
        )
    except HTTPException:
        raise
    except Exception as e:
        log_event("api_error", {"endpoint": "/process", "error": str(e)}, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/invoices")
async def get_invoices(status: Optional[str] = None):
    """Get all invoices, optionally filtered by status."""
    invoices = load_invoices()
    if status:
        invoices = [inv for inv in invoices if inv.get("status") == status]
    return {"invoices": invoices}


@app.get("/api/invoices/{invoice_id}")
async def get_invoice(invoice_id: str):
    """Get a specific invoice by ID."""
    invoices = load_invoices()
    invoice = next((inv for inv in invoices if inv.get("id") == invoice_id), None)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


@app.get("/api/invoices/flagged/list")
async def get_flagged_invoices():
    """Get all flagged invoices."""
    invoices = load_invoices()
    flagged = [inv for inv in invoices if inv.get("status") == "flagged"]
    return {"invoices": flagged}


@app.get("/api/invoices/escalated/list")
async def get_escalated_invoices():
    """Get all escalated invoices."""
    invoices = load_invoices()
    escalated = [inv for inv in invoices if inv.get("status") == "escalated"]
    return {"invoices": escalated}


@app.get("/api/invoices/{invoice_id}/trace")
async def get_invoice_trace_endpoint(invoice_id: str):
    """
    Get audit trail/timeline for a specific invoice.
    Returns chronological trace of all agent actions and events.
    """
    try:
        invoices = load_invoices()
        invoice = next((inv for inv in invoices if inv.get("id") == invoice_id), None)
        
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        # Get trace events
        trace = get_invoice_trace(invoice_id=invoice_id, invoice_number=invoice.get("invoice_number"))
        
        return {
            "invoice_id": invoice_id,
            "invoice_number": invoice.get("invoice_number"),
            "trace": trace,
            "event_count": len(trace)
        }
    except HTTPException:
        raise
    except Exception as e:
        log_event("trace_error", {
            "invoice_id": invoice_id,
            "error": str(e)
        }, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/events")
async def get_events():
    """Get all billable events."""
    events = load_events()
    return {"events": events}


@app.get("/api/workflow/graph")
async def get_workflow_graph():
    """Get workflow graph structure information."""
    try:
        graph_info = get_workflow().get_graph_info()
        return graph_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/invoices/{invoice_id}/escalate")
async def escalate_invoice(invoice_id: str):
    """
    Escalate an invoice for manual review.
    Changes status to 'escalated' and adds escalation timestamp.
    """
    try:
        invoices = load_invoices()
        invoice = next((inv for inv in invoices if inv.get("id") == invoice_id), None)
        
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        # Update invoice status to escalated
        updated_invoice = update_invoice(invoice_id, {
            "status": "escalated",
            "escalated_at": datetime.now().isoformat(),
            "escalated": True
        })
        
        log_event("invoice_escalated", {
            "invoice_id": invoice_id,
            "invoice_number": invoice.get("invoice_number"),
            "previous_status": invoice.get("status"),
            "escalated_at": updated_invoice.get("escalated_at"),
            "escalated_by": "user"  # In production, would track user ID
        })
        
        return {
            "message": "Invoice escalated successfully",
            "invoice": updated_invoice
        }
    except HTTPException:
        raise
    except Exception as e:
        log_event("escalation_error", {
            "invoice_id": invoice_id,
            "error": str(e)
        }, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/invoices/{invoice_id}/approve")
async def approve_invoice(invoice_id: str):
    """
    Approve a pending invoice.
    Changes status to 'approved' and records approval timestamp.
    """
    try:
        invoices = load_invoices()
        invoice = next((inv for inv in invoices if inv.get("id") == invoice_id), None)
        
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        if invoice.get("status") != "pending":
            raise HTTPException(
                status_code=400, 
                detail=f"Invoice status is '{invoice.get('status')}', only pending invoices can be approved"
            )
        
        # Update invoice status to approved
        updated_invoice = update_invoice(invoice_id, {
            "status": "approved",
            "approved_at": datetime.now().isoformat(),
            "approved_by": "manager"  # In production, would track user ID
        })
        
        log_event("invoice_approved", {
            "invoice_id": invoice_id,
            "invoice_number": invoice.get("invoice_number"),
            "previous_status": invoice.get("status"),
            "approved_at": updated_invoice.get("approved_at"),
            "approved_by": "manager"
        })
        
        return {
            "message": "Invoice approved successfully",
            "invoice": updated_invoice
        }
    except HTTPException:
        raise
    except Exception as e:
        log_event("approval_error", {
            "invoice_id": invoice_id,
            "error": str(e)
        }, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


class DenyRequest(BaseModel):
    reason: Optional[str] = None


@app.post("/api/invoices/{invoice_id}/deny")
async def deny_invoice(invoice_id: str, request: Optional[DenyRequest] = None):
    """
    Deny/reject a pending invoice.
    Changes status to 'rejected' and records rejection timestamp and reason.
    """
    try:
        invoices = load_invoices()
        invoice = next((inv for inv in invoices if inv.get("id") == invoice_id), None)
        
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        if invoice.get("status") != "pending":
            raise HTTPException(
                status_code=400,
                detail=f"Invoice status is '{invoice.get('status')}', only pending invoices can be denied"
            )
        
        # Get rejection reason from request body if provided
        reason = None
        if request:
            reason = request.reason
        
        # Update invoice status to rejected
        updates = {
            "status": "rejected",
            "rejected_at": datetime.now().isoformat(),
            "rejected_by": "manager"  # In production, would track user ID
        }
        if reason:
            updates["rejection_reason"] = reason
        
        updated_invoice = update_invoice(invoice_id, updates)
        
        log_event("invoice_denied", {
            "invoice_id": invoice_id,
            "invoice_number": invoice.get("invoice_number"),
            "previous_status": invoice.get("status"),
            "rejected_at": updated_invoice.get("rejected_at"),
            "rejected_by": "manager",
            "rejection_reason": reason
        })
        
        return {
            "message": "Invoice denied successfully",
            "invoice": updated_invoice
        }
    except HTTPException:
        raise
    except Exception as e:
        log_event("denial_error", {
            "invoice_id": invoice_id,
            "error": str(e)
        }, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/invoices/pending/list")
async def get_pending_invoices():
    """Get all pending invoices awaiting manager review."""
    invoices = load_invoices()
    pending = [inv for inv in invoices if inv.get("status") == "pending"]
    return {"invoices": pending}


@app.post("/api/reset/cleanup")
async def cleanup_invoices():
    """
    Clear all invoices from the system.
    This removes all invoice data but keeps events.json intact.
    Useful for starting fresh before seeding demo data.
    """
    try:
        count = clear_all_invoices()
        return {
            "message": f"Successfully cleared {count} invoices",
            "deleted_count": count
        }
    except Exception as e:
        log_event("cleanup_error", {"error": str(e)}, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/reset/seed")
async def seed_invoices():
    """
    Create comprehensive seed data covering all use cases.
    Distribution: ~80% approved (20 invoices), ~20% flagged/escalated (3 invoices), 
    plus 3 pending invoices for the pending review workflow.
    
    Total: 34 invoices covering:
    - UC-1: Generate Invoice (can process from events)
    - UC-2: View Dashboard (all statuses visible)
    - UC-3: Review Flagged Invoice (2 flagged invoices)
    - UC-4: View Invoice Details (all invoices)
    - UC-5: Escalate Invoice (can escalate flagged ones)
    - UC-6: View Escalated Invoices (1 escalated invoice)
    - UC-7: View Audit Trail (all invoices have audit trail)
    - UC-8: Approve Pending Invoice (3 pending invoices)
    - UC-9: Deny Pending Invoice (3 pending invoices)
    - UC-10: View Pending Invoices (3 pending invoices)
    
    Pod-Specific Test Data:
    - Pod 1 (Compliance): 2 invoices (incorrect tax, regulatory violation)
    - Pod 2 (Validation): 2 invoices (missing field, invalid amount)
    - Pod 7 (Tool Use): 2 invoices (tax ID, foreign currency)
    - Pod 10 (Interpretation): 2 invoices (ambiguous descriptions, different formats)
    """
    try:
        seed_invoices = create_seed_data()
        
        # Count by status
        status_counts = {}
        for inv in seed_invoices:
            status = inv.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "message": "Seed data created successfully",
            "total_invoices": len(seed_invoices),
            "status_breakdown": status_counts,
            "invoices": seed_invoices
        }
    except Exception as e:
        log_event("seed_error", {"error": str(e)}, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/reset")
async def reset_system():
    """
    Reset the system: clear all invoices and create fresh seed data.
    This is a convenience endpoint that combines cleanup + seed in one call.
    
    Perfect for:
    - Starting fresh for POC demonstrations
    - Resetting to known state for testing
    - Showcasing all use cases with proper data distribution
    """
    try:
        # Cleanup first
        deleted_count = clear_all_invoices()
        
        # Then seed
        seed_invoices = create_seed_data()
        
        # Count by status
        status_counts = {}
        for inv in seed_invoices:
            status = inv.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "message": "System reset successfully",
            "deleted_count": deleted_count,
            "created_count": len(seed_invoices),
            "status_breakdown": status_counts,
            "invoices": seed_invoices
        }
    except Exception as e:
        log_event("reset_error", {"error": str(e)}, level="ERROR")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


