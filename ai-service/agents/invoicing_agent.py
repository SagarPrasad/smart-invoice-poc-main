"""
Invoicing Agent: Generates invoice drafts from billable events.
Uses Ollama model (configured in config.py) for intelligent invoice generation.
"""
import json
from datetime import datetime
from typing import Dict, Any
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from schema.invoice import Invoice, InvoiceItem, BillableEvent
from service.logs import log_event, create_trace_entry
from config import MODEL_NAME, OLLAMA_URL, LLM_TIMEOUT, LLM_TEMPERATURE


class InvoicingAgent:
    def __init__(self):
        self.llm = Ollama(
            base_url=OLLAMA_URL,
            model=MODEL_NAME,
            timeout=LLM_TIMEOUT,
            temperature=LLM_TEMPERATURE
        )
        
        self.prompt_template = PromptTemplate(
            input_variables=["event", "customer_history"],
            template="""Generate invoice JSON from event. Return ONLY JSON, no text.

Event: {event}
History: {customer_history}

JSON format:
{{
  "invoice_number": "INV-2024-001",
  "vendor": "Cloud Services Inc",
  "customer": "<from event>",
  "date": "<event date>",
  "due_date": "<date + 30 days>",
  "items": [{{"description": "<service + metadata>", "quantity": <qty>, "unit_price": <price>, "total": <qty*price>}}],
  "subtotal": <items total>,
  "tax": <subtotal * 0.10>,
  "total": <subtotal + tax>
}}"""
        )
    
    def generate_invoice(self, event: Dict[str, Any], customer_history: list = None, correlation_id: str = None) -> Invoice:
        """
        Generate an invoice draft from a billable event.
        
        Args:
            event: Billable event dictionary
            customer_history: List of previous invoices for this customer
            correlation_id: Optional correlation ID for trace tracking
        
        Returns:
            Invoice object
        """
        event_id = event.get("id")
        start_time = datetime.now()
        
        # Log start
        log_event("invoicing_agent_start", {
            "event_id": event_id,
            "customer": event.get("customer"),
            "correlation_id": correlation_id
        }, correlation_id=correlation_id)
        
        try:
            # Format customer history for prompt (limit to last 2 for speed)
            if not customer_history:
                history_str = "None"
            else:
                # Only include essential fields, limit to 2 most recent
                recent = customer_history[:2]
                history_str = json.dumps(
                    [{"total": inv.get("total"), "date": inv.get("date")} 
                     for inv in recent], 
                    separators=(',', ':')  # Compact JSON
                )
            
            # Generate invoice using LLM (compact JSON for speed)
            prompt = self.prompt_template.format(
                event=json.dumps(event, separators=(',', ':')),  # Compact JSON
                customer_history=history_str
            )
            
            # Log LLM call
            log_event("invoicing_agent_llm_call", {
                "event_id": event_id,
                "model": MODEL_NAME,
                "prompt_length": len(prompt),
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            response = self.llm.invoke(prompt)
            
            llm_time = datetime.now()
            processing_time = (llm_time - start_time).total_seconds()
            
            # Clean response (remove markdown code blocks if present)
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            # Parse JSON response
            invoice_data = json.loads(response)
            
            # Create Invoice object
            invoice = Invoice(
                invoice_number=invoice_data.get("invoice_number", f"INV-{event.get('date', '').replace('-', '')}-{event.get('id', '')[-3:]}"),
                vendor=invoice_data.get("vendor", "Cloud Services Inc"),
                customer=invoice_data.get("customer", event.get("customer")),
                date=invoice_data.get("date", event.get("date")),
                due_date=invoice_data.get("due_date"),
                items=[
                    InvoiceItem(**item) for item in invoice_data.get("items", [])
                ],
                subtotal=invoice_data.get("subtotal", 0),
                tax=invoice_data.get("tax", 0),
                total=invoice_data.get("total", 0),
                status="draft"
            )
            
            # Log success with trace
            end_time = datetime.now()
            total_time = (end_time - start_time).total_seconds()
            log_event("invoicing_agent_success", {
                "event_id": event_id,
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "customer": invoice.customer,
                "total": invoice.total,
                "processing_time_seconds": total_time,
                "llm_time_seconds": processing_time,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            return invoice
            
        except json.JSONDecodeError as e:
            # Fallback: create invoice directly from event
            log_event("invoicing_agent_error", {
                "event_id": event_id,
                "error": f"JSON decode error: {e}",
                "response": response[:500] if 'response' in locals() else None,
                "correlation_id": correlation_id
            }, level="ERROR", correlation_id=correlation_id)
            raise ValueError(f"Failed to parse LLM response as JSON: {e}. Response: {response if 'response' in locals() else 'N/A'}")
        except Exception as e:
            log_event("invoicing_agent_error", {
                "event_id": event_id,
                "error": str(e),
                "correlation_id": correlation_id
            }, level="ERROR", correlation_id=correlation_id)
            raise
    
    def _create_fallback_invoice(self, event: Dict[str, Any]) -> Invoice:
        """Fallback method to create invoice directly from event data."""
        from datetime import datetime, timedelta
        
        event_date = datetime.fromisoformat(event.get("date", datetime.now().isoformat()[:10]))
        due_date = (event_date + timedelta(days=30)).isoformat()[:10]
        
        item_total = event.get("quantity", 0) * event.get("unit_price", 0)
        subtotal = item_total
        tax = subtotal * 0.10
        total = subtotal + tax
        
        return Invoice(
            invoice_number=f"INV-{event.get('date', '').replace('-', '')}-{event.get('id', '')[-3:]}",
            vendor="Cloud Services Inc",
            customer=event.get("customer", "Unknown"),
            date=event.get("date", datetime.now().isoformat()[:10]),
            due_date=due_date,
            items=[
                InvoiceItem(
                    description=f"{event.get('service', 'Service')}: {event.get('description', '')}",
                    quantity=event.get("quantity", 1),
                    unit_price=event.get("unit_price", 0),
                    total=item_total
                )
            ],
            subtotal=subtotal,
            tax=tax,
            total=total,
            status="draft"
        )

