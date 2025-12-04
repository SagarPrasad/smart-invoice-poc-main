from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class InvoiceStatus(str, Enum):
    DRAFT = "draft"
    PENDING = "pending"
    APPROVED = "approved"
    FLAGGED = "flagged"
    ESCALATED = "escalated"
    REJECTED = "rejected"


class InvoiceItem(BaseModel):
    description: str
    quantity: float = 1.0
    unit_price: float
    total: float

    def model_post_init(self, __context):
        if not self.total:
            self.total = self.quantity * self.unit_price


class Invoice(BaseModel):
    id: Optional[str] = None
    invoice_number: str
    vendor: str
    customer: str
    date: str
    due_date: str
    items: List[InvoiceItem]
    subtotal: float
    tax: float = 0.0
    total: float
    status: InvoiceStatus = InvoiceStatus.DRAFT
    created_at: Optional[str] = None
    fraud_score: Optional[float] = None
    fraud_reasons: Optional[List[str]] = None

    def model_post_init(self, __context):
        if not self.subtotal:
            self.subtotal = sum(item.total for item in self.items)
        if not self.total:
            self.total = self.subtotal + self.tax
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class BillableEvent(BaseModel):
    id: str
    customer: str
    service: str
    description: str
    quantity: float
    unit_price: float
    date: str
    metadata: Optional[dict] = None

