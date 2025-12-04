"""
LangGraph Workflow: Orchestrates invoice generation and fraud detection.
Workflow: Node 1 (Invoicing) -> Node 2 (Fraud) -> Node 3 (Decision)
"""
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from agents.invoicing_agent import InvoicingAgent
from agents.fraud_agent import FraudAgent
from schema.invoice import Invoice, InvoiceStatus
from service.logs import log_event
import json
import uuid
from datetime import datetime


class WorkflowState(TypedDict):
    """State passed through the workflow."""
    event: dict
    invoice: Invoice
    fraud_score: float
    fraud_reasons: list
    customer_history: list
    decision: str
    error: str
    correlation_id: str  # For trace tracking


class InvoiceWorkflow:
    def __init__(self):
        self.invoicing_agent = InvoicingAgent()
        self.fraud_agent = FraudAgent()
        self.graph = self._build_graph()
    
    def get_graph_info(self) -> dict:
        """
        Get graph structure information.
        Returns nodes, edges, and state schema.
        """
        return {
            "nodes": [
                {
                    "id": "invoicing",
                    "name": "Invoice Generation",
                    "description": "Generates invoice from billable event using Ollama Llama3",
                    "function": "_invoicing_node"
                },
                {
                    "id": "fraud_detection",
                    "name": "Fraud Detection",
                    "description": "Analyzes invoice for fraud indicators using Ollama Llama3",
                    "function": "_fraud_detection_node"
                },
                {
                    "id": "finalize",
                    "name": "Finalize Decision",
                    "description": "Makes final decision based on fraud score",
                    "function": "_decision_node"
                }
            ],
            "edges": [
                {"from": "START", "to": "invoicing"},
                {"from": "invoicing", "to": "fraud_detection"},
                {"from": "fraud_detection", "to": "finalize"},
                {"from": "finalize", "to": "END"}
            ],
            "state_schema": {
                "event": "dict - Billable event data",
                "invoice": "Invoice - Generated invoice object",
                "fraud_score": "float - Fraud risk score (0.0-1.0)",
                "fraud_reasons": "list - List of fraud indicators",
                "customer_history": "list - Previous invoices for customer",
                "decision": "str - Final decision (approved/pending/flagged/rejected)",
                "error": "str - Error message if any"
            }
        }
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(WorkflowState)
        
        # Add nodes
        workflow.add_node("invoicing", self._invoicing_node)
        workflow.add_node("fraud_detection", self._fraud_detection_node)
        workflow.add_node("finalize", self._decision_node)  # Renamed from "decision" to avoid conflict with state key
        
        # Define edges
        workflow.set_entry_point("invoicing")
        workflow.add_edge("invoicing", "fraud_detection")
        workflow.add_edge("fraud_detection", "finalize")
        workflow.add_edge("finalize", END)
        
        return workflow.compile()
    
    def _invoicing_node(self, state: WorkflowState) -> WorkflowState:
        """Node 1: Generate invoice from event."""
        correlation_id = state.get("correlation_id")
        try:
            event = state["event"]
            customer_history = state.get("customer_history", [])
            
            log_event("workflow_node_start", {
                "node": "invoicing",
                "event_id": event.get("id"),
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            invoice = self.invoicing_agent.generate_invoice(event, customer_history, correlation_id)
            
            log_event("workflow_node_complete", {
                "node": "invoicing",
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            return {
                **state,
                "invoice": invoice,
                "error": None
            }
        except Exception as e:
            log_event("workflow_error", {
                "node": "invoicing",
                "error": str(e),
                "correlation_id": correlation_id
            }, level="ERROR", correlation_id=correlation_id)
            return {
                **state,
                "error": f"Invoicing failed: {str(e)}"
            }
    
    def _fraud_detection_node(self, state: WorkflowState) -> WorkflowState:
        """Node 2: Analyze invoice for fraud."""
        correlation_id = state.get("correlation_id")
        try:
            invoice = state.get("invoice")
            
            # Check if invoice exists (previous node may have failed)
            if invoice is None:
                log_event("workflow_error", {
                    "node": "fraud_detection",
                    "error": "No invoice available - invoicing node may have failed",
                    "correlation_id": correlation_id
                }, level="ERROR", correlation_id=correlation_id)
                return {
                    **state,
                    "error": state.get("error") or "Fraud detection skipped: No invoice available"
                }
            
            customer_history = state.get("customer_history", [])
            
            log_event("workflow_node_start", {
                "node": "fraud_detection",
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            analysis = self.fraud_agent.analyze_fraud(invoice, customer_history, correlation_id)
            
            # Update invoice with fraud data
            invoice.fraud_score = analysis["fraud_score"]
            invoice.fraud_reasons = analysis["fraud_reasons"]
            
            log_event("workflow_node_complete", {
                "node": "fraud_detection",
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "fraud_score": analysis["fraud_score"],
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            return {
                **state,
                "fraud_score": analysis["fraud_score"],
                "fraud_reasons": analysis["fraud_reasons"],
                "invoice": invoice,
                "error": None
            }
        except Exception as e:
            log_event("workflow_error", {
                "node": "fraud_detection",
                "error": str(e),
                "correlation_id": correlation_id
            }, level="ERROR", correlation_id=correlation_id)
            return {
                **state,
                "error": f"Fraud detection failed: {str(e)}"
            }
    
    def _decision_node(self, state: WorkflowState) -> WorkflowState:
        """Node 3: Make final decision based on fraud score."""
        correlation_id = state.get("correlation_id")
        try:
            invoice = state.get("invoice")
            fraud_score = state.get("fraud_score", 0.0)
            
            # Check if invoice exists (previous nodes may have failed)
            if invoice is None:
                log_event("workflow_error", {
                    "node": "finalize",
                    "error": "No invoice available - previous nodes may have failed",
                    "previous_error": state.get("error"),
                    "correlation_id": correlation_id
                }, level="ERROR", correlation_id=correlation_id)
                return {
                    **state,
                    "decision": "error",
                    "error": state.get("error") or "Decision failed: No invoice was generated"
                }
            
            log_event("workflow_node_start", {
                "node": "finalize",
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "fraud_score": fraud_score,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            # Decision logic - check for error first
            if state.get("error"):
                decision = "error"
                invoice.status = InvoiceStatus.REJECTED
            elif fraud_score >= 0.7:
                decision = "flagged"
                invoice.status = InvoiceStatus.FLAGGED
            elif fraud_score >= 0.4:
                decision = "review"
                invoice.status = InvoiceStatus.PENDING
            else:
                decision = "approved"
                invoice.status = InvoiceStatus.APPROVED
            
            log_event("workflow_completed", {
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "decision": decision,
                "fraud_score": fraud_score,
                "status": invoice.status.value,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            log_event("workflow_node_complete", {
                "node": "finalize",
                "invoice_number": invoice.invoice_number,
                "invoice_id": invoice.id,
                "decision": decision,
                "correlation_id": correlation_id
            }, correlation_id=correlation_id)
            
            return {
                **state,
                "decision": decision,
                "invoice": invoice
            }
        except Exception as e:
            log_event("workflow_error", {
                "node": "finalize",
                "error": str(e),
                "correlation_id": correlation_id
            }, level="ERROR", correlation_id=correlation_id)
            return {
                **state,
                "decision": "error",
                "error": f"Decision failed: {str(e)}"
            }
    
    def run(self, event: dict, customer_history: list = None) -> dict:
        """
        Execute the workflow.
        
        Args:
            event: Billable event dictionary
            customer_history: List of previous invoices for this customer
        
        Returns:
            Dictionary with invoice, fraud analysis, and decision
        """
        # Generate correlation ID for trace tracking
        correlation_id = f"wf-{uuid.uuid4().hex[:8]}"
        
        log_event("workflow_started", {
            "event_id": event.get("id"),
            "customer": event.get("customer"),
            "correlation_id": correlation_id
        }, correlation_id=correlation_id)
        
        initial_state: WorkflowState = {
            "event": event,
            "invoice": None,
            "fraud_score": 0.0,
            "fraud_reasons": [],
            "customer_history": customer_history or [],
            "decision": "pending",
            "error": None,
            "correlation_id": correlation_id
        }
        
        result = self.graph.invoke(initial_state)
        
        # Convert invoice to dict for JSON serialization
        invoice_dict = result["invoice"].model_dump() if result["invoice"] else None
        
        return {
            "invoice": invoice_dict,
            "fraud_score": result.get("fraud_score", 0.0),
            "fraud_reasons": result.get("fraud_reasons", []),
            "decision": result.get("decision", "error"),
            "error": result.get("error")
        }

