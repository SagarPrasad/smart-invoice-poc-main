from typing import Dict, Any
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from config import MODEL_NAME, OLLAMA_URL, QUERY_SERVICE_TIMEOUT

from services.vector_store import VectorStore


class QueryService:
    def __init__(self):
        self.llm = Ollama(
            base_url=OLLAMA_URL,
            model=MODEL_NAME,
            timeout=QUERY_SERVICE_TIMEOUT
        )
        self.vector_store = VectorStore()
    
    def query(self, invoice_id: str, query: str) -> Dict[str, Any]:
        """
        Answer a natural language question about an invoice.
        """
        try:
            # Get invoice data
            invoice_data = self.vector_store.get_invoice(invoice_id)
            if not invoice_data:
                return {
                    "answer": "I couldn't find the invoice. Please process it first.",
                    "sources": []
                }
            
            # Search for relevant chunks
            relevant_chunks = self.vector_store.search(invoice_id, query, top_k=3)
            
            # Build context
            context_parts = [f"Invoice Data:\n{str(invoice_data)}"]
            sources = []
            
            for chunk in relevant_chunks:
                context_parts.append(f"\nRelevant Information:\n{chunk['document']}")
                if chunk.get("metadata"):
                    sources.append(chunk["metadata"].get("source", "invoice"))
            
            context = "\n\n".join(context_parts)
            
            # Generate answer using LLM
            prompt_template = PromptTemplate(
                input_variables=["context", "query"],
                template="""You are a helpful assistant that answers questions about invoices.
Use the provided invoice data and context to answer the user's question accurately.
If the information is not available in the invoice, say so clearly.

Context:
{context}

Question: {query}

Answer:"""
            )
            
            prompt = prompt_template.format(context=context, query=query)
            response = self.llm.invoke(prompt)
            
            return {
                "answer": response.strip() if isinstance(response, str) else response.content.strip(),
                "sources": list(set(sources)) if sources else []
            }
        except Exception as e:
            return {
                "answer": f"I encountered an error while processing your question: {str(e)}",
                "sources": []
            }



