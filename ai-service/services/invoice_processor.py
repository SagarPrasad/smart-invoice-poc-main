import os
import uuid
from typing import Dict, Any, Optional
from fastapi import UploadFile
import pytesseract
from PIL import Image
from pdf2image import convert_from_bytes
import io

from services.langgraph_workflow import InvoiceWorkflow
from services.vector_store import VectorStore


class InvoiceProcessor:
    def __init__(self):
        self.workflow = InvoiceWorkflow()
        self.vector_store = VectorStore()
        
    async def process_invoice(self, file: UploadFile) -> Dict[str, Any]:
        """
        Process an invoice file and extract structured data using LangGraph workflow.
        """
        try:
            # Read file content
            contents = await file.read()
            
            # Extract text from image or PDF
            text = await self._extract_text(contents, file.content_type)
            
            if not text or len(text.strip()) < 10:
                return {
                    "extracted_data": {},
                    "confidence": 0.0,
                    "invoice_id": None,
                    "errors": ["Could not extract text from the invoice"],
                    "suggestions": ["Please ensure the invoice image is clear and readable"]
                }
            
            # Process through LangGraph workflow
            result = self.workflow.process(text)
            
            # Generate invoice ID
            invoice_id = str(uuid.uuid4())
            
            # Store in vector database for querying
            self.vector_store.store_invoice(invoice_id, text, result.get("extracted_data", {}))
            
            return {
                "extracted_data": result.get("extracted_data", {}),
                "confidence": result.get("confidence", 0.8),
                "invoice_id": invoice_id,
                "suggestions": result.get("suggestions", []),
                "errors": result.get("errors", [])
            }
        except Exception as e:
            return {
                "extracted_data": {},
                "confidence": 0.0,
                "invoice_id": None,
                "errors": [str(e)],
                "suggestions": []
            }
    
    async def _extract_text(self, contents: bytes, content_type: str) -> str:
        """
        Extract text from image or PDF using OCR.
        """
        try:
            if content_type == "application/pdf":
                # Convert PDF to images
                images = convert_from_bytes(contents)
                text_parts = []
                for image in images:
                    text = pytesseract.image_to_string(image)
                    text_parts.append(text)
                return "\n\n".join(text_parts)
            else:
                # Process image directly
                image = Image.open(io.BytesIO(contents))
                text = pytesseract.image_to_string(image)
                return text
        except Exception as e:
            print(f"Error extracting text: {e}")
            return ""
    
    async def get_invoice(self, invoice_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve invoice data from vector store.
        """
        return self.vector_store.get_invoice(invoice_id)



