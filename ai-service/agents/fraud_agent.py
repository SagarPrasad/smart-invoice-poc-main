"""
Fraud Agent: Analyzes invoices for fraud indicators.
Uses Ollama model (configured in config.py) to detect suspicious patterns.
"""
import json
from datetime import datetime
from typing import Dict, Any, List
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from schema.invoice import Invoice
from service.logs import log_event, create_trace_entry
from config import MODEL_NAME, OLLAMA_URL, LLM_TIMEOUT, LLM_TEMPERATURE


class FraudAgent:
    def __init__(self):
        self.llm = Ollama(
            base_url=OLLAMA_URL,
            model=MODEL_NAME,
            timeout=LLM_TIMEOUT,
            temperature=LLM_TEMPERATURE
        )
        
        self.prompt_template = PromptTemplate(
            input_variables=["invoice", "history"],
            template="""Analyze invoice for fraud. Return ONLY JSON.

Invoice: {invoice}
History: {history}

Check: high amounts vs history, suspicious prices, new customer, round numbers.

Return JSON:
{{
  "risk_score": <0.0-1.0>,
  "reasons": ["<reason1>", "<reason2>"]
}}"""
        )
    
    def analyze_fraud(self, invoice: Invoice, history: List[Dict[str, Any]] = None, correlation_id: str = None) -> Dict[str, Any]:
        """
        Analyze an invoice for fraud indicators.
        
        Args:
            invoice: Invoice object to analyze
            history: List of previous invoices for this customer
            correlation_id: Optional correlation ID for trace tracking
        
        Returns:
            Dictionary with 'fraud_score' (0.0-1.0) and 'fraud_reasons' (list of strings)
        """
        start_time = datetime.now()
        invoice_number = invoice.invoice_number if hasattr(invoice, 'invoice_number') else None
        invoice_id = invoice.id if hasattr(invoice, 'id') else None
        
        # Log start
        log_event("fraud_agent_start", {
            "invoice_number": invoice_number,
            "invoice_id": invoice_id,
            "correlation_id": correlation_id
        }, correlation_id=correlation_id)
        
        try:
            # Format history for prompt (limit to last 2 for speed)
            if not history:
                history_str = "None"
            else:
                # Only include essential fields, limit to 2 most recent
                recent = history[:2]
                history_str = json.dumps(
                    [{"total": inv.get("total"), "date": inv.get("date")} 
                     for inv in recent], 
                    separators=(',', ':')  # Compact JSON
                )
            
            # Format invoice for prompt (compact JSON)
            invoice_dict = invoice.model_dump()
            # Only include essential fields for fraud detection
            essential_invoice = {
                "total": invoice_dict.get("total"),
                "subtotal": invoice_dict.get("subtotal"),
                "items": [
                    {"quantity": item.get("quantity"), "unit_price": item.get("unit_price"), "total": item.get("total")}
                    for item in invoice_dict.get("items", [])
                ],
                "customer": invoice_dict.get("customer"),
                "date": invoice_dict.get("date")
            }
            invoice_str = json.dumps(essential_invoice, separators=(',', ':'), default=str)
            
            # Generate fraud analysis using LLM
            prompt = self.prompt_template.format(
                invoice=invoice_str,
                history=history_str
            )
            
            # Log LLM call
            log_event("fraud_agent_llm_call", {
                "invoice_number": invoice_number,
                "invoice_id": invoice_id,
                "model": MODEL_NAME,
                "prompt_length": len(prompt),
                "history_count": len(history) if history else 0,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            response = self.llm.invoke(prompt)
            
            llm_time = datetime.now()
            processing_time = (llm_time - start_time).total_seconds()
            
            # Clean response
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            # Parse JSON response
            analysis = json.loads(response)
            
            fraud_score = float(analysis.get("risk_score", 0.0))
            fraud_reasons = analysis.get("reasons", [])
            
            # Ensure score is in valid range
            fraud_score = max(0.0, min(1.0, fraud_score))
            
            # Log success with trace
            end_time = datetime.now()
            total_time = (end_time - start_time).total_seconds()
            log_event("fraud_analysis_completed", {
                "invoice_number": invoice_number,
                "invoice_id": invoice_id,
                "fraud_score": fraud_score,
                "reasons_count": len(fraud_reasons),
                "processing_time_seconds": total_time,
                "llm_time_seconds": processing_time,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            return {
                "fraud_score": fraud_score,
                "fraud_reasons": fraud_reasons
            }
            
        except json.JSONDecodeError as e:
            # Fallback: simple rule-based analysis
            log_event("fraud_analysis_fallback", {
                "invoice_number": invoice_number,
                "invoice_id": invoice_id,
                "error": str(e),
                "correlation_id": correlation_id
            }, level="WARNING", correlation_id=correlation_id)
            
            return self._fallback_analysis(invoice, history)
        except Exception as e:
            log_event("fraud_analysis_error", {
                "invoice_number": invoice_number,
                "invoice_id": invoice_id,
                "error": str(e),
                "correlation_id": correlation_id
            }, level="ERROR", correlation_id=correlation_id)
            
            return {
                "fraud_score": 0.5,  # Default to medium risk on error
                "fraud_reasons": ["Unable to complete full analysis due to technical error"]
            }
    
    def _fallback_analysis(self, invoice: Invoice, history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Fallback rule-based fraud detection."""
        reasons = []
        risk_score = 0.0
        
        if not history or len(history) == 0:
            risk_score += 0.2
            reasons.append("New customer with no payment history")
        
        if history:
            # Calculate average invoice amount
            avg_amount = sum(inv.get("total", 0) for inv in history) / len(history)
            
            # Check if current invoice is significantly higher
            if invoice.total > avg_amount * 2:
                risk_score += 0.4
                reasons.append(f"Invoice amount (${invoice.total:,.2f}) is more than 2x the average (${avg_amount:,.2f})")
            
            # Check for unusual unit prices
            for item in invoice.items:
                if item.unit_price > 1000:
                    risk_score += 0.2
                    reasons.append(f"Unusually high unit price: ${item.unit_price:,.2f}")
                    break
        
        # Check for round numbers (potential red flag)
        if invoice.total % 1000 == 0 and invoice.total > 1000:
            risk_score += 0.1
            reasons.append("Invoice total is a round number (potential indicator)")
        
        # Cap risk score at 1.0
        risk_score = min(1.0, risk_score)
        
        if risk_score < 0.3:
            reasons = []  # Only include reasons if risk is meaningful
        
        return {
            "fraud_score": risk_score,
            "fraud_reasons": reasons
        }

