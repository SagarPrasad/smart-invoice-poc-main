from typing import Dict, Any, TypedDict
from langchain_community.llms import Ollama
from langgraph.graph import StateGraph, END
from langchain.prompts import PromptTemplate
from config import MODEL_NAME, OLLAMA_URL, WORKFLOW_TIMEOUT
import json

# Initialize LLM
llm = Ollama(
    base_url=OLLAMA_URL,
    model=MODEL_NAME,
    timeout=WORKFLOW_TIMEOUT
)


class InvoiceState(TypedDict):
    raw_text: str
    extracted_data: Dict[str, Any]
    confidence: float
    suggestions: list
    errors: list


class InvoiceWorkflow:
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow for invoice processing.
        """
        workflow = StateGraph(InvoiceState)
        
        # Add nodes
        workflow.add_node("extract", self._extract_data)
        workflow.add_node("validate", self._validate_data)
        workflow.add_node("enrich", self._enrich_data)
        
        # Define edges
        workflow.set_entry_point("extract")
        workflow.add_edge("extract", "validate")
        workflow.add_edge("validate", "enrich")
        workflow.add_edge("enrich", END)
        
        return workflow.compile()
    
    def _extract_data(self, state: InvoiceState) -> InvoiceState:
        """
        Extract structured data from raw invoice text.
        """
        prompt_template = PromptTemplate(
            input_variables=["text"],
            template="""You are an expert at extracting structured data from invoices.
Extract the following information from the invoice text:
- vendor: Company/vendor name
- invoiceNumber: Invoice number
- date: Invoice date
- dueDate: Due date (if available)
- total: Total amount
- items: List of line items with description, quantity, unitPrice, total
- status: Payment status if mentioned

Return ONLY valid JSON, no additional text.

Invoice text:
{text}

JSON:"""
        )
        
        prompt = prompt_template.format(text=state["raw_text"])
        response = llm.invoke(prompt)
        
        try:
            # Try to parse JSON from response
            content = response.strip() if isinstance(response, str) else response.content.strip()
            # Remove markdown code blocks if present
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            extracted = json.loads(content)
            state["extracted_data"] = extracted
            state["confidence"] = 0.9
        except json.JSONDecodeError:
            state["extracted_data"] = {}
            state["confidence"] = 0.3
            state["errors"].append("Failed to parse extracted data as JSON")
        
        return state
    
    def _validate_data(self, state: InvoiceState) -> InvoiceState:
        """
        Validate extracted data and check for missing fields.
        """
        data = state["extracted_data"]
        suggestions = []
        errors = []
        
        # Check for required fields
        if not data.get("vendor"):
            suggestions.append("Vendor name not found. Please verify manually.")
        if not data.get("invoiceNumber"):
            suggestions.append("Invoice number not found. Please verify manually.")
        if not data.get("total"):
            errors.append("Total amount not found. This is critical information.")
        if not data.get("date"):
            suggestions.append("Invoice date not found. Please verify manually.")
        
        # Validate total calculation if items exist
        if data.get("items") and data.get("total"):
            items_total = sum(
                item.get("total", 0) or item.get("unitPrice", 0) * (item.get("quantity", 1) or 1)
                for item in data["items"]
            )
            if abs(items_total - data["total"]) > 0.01:
                suggestions.append(
                    f"Total mismatch: Calculated {items_total:.2f} vs stated {data['total']:.2f}"
                )
        
        state["suggestions"] = suggestions
        state["errors"] = errors
        
        return state
    
    def _enrich_data(self, state: InvoiceState) -> InvoiceState:
        """
        Enrich data with additional metadata and formatting.
        """
        data = state["extracted_data"]
        
        # Add metadata
        if "metadata" not in data:
            data["metadata"] = {}
        
        data["metadata"]["processing_method"] = "langgraph_workflow"
        data["metadata"]["confidence"] = state["confidence"]
        
        # Format dates if present
        # (In production, you'd use a proper date parser)
        
        return state
    
    def process(self, text: str) -> Dict[str, Any]:
        """
        Process invoice text through the workflow.
        """
        initial_state: InvoiceState = {
            "raw_text": text,
            "extracted_data": {},
            "confidence": 0.0,
            "suggestions": [],
            "errors": []
        }
        
        # Use invoke for sync operations (Ollama LLM is sync)
        result = self.graph.invoke(initial_state)
        
        return {
            "extracted_data": result["extracted_data"],
            "confidence": result["confidence"],
            "suggestions": result["suggestions"],
            "errors": result["errors"]
        }



