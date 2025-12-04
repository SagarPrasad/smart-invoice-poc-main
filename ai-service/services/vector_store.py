import os
import chromadb
from chromadb.config import Settings
from typing import Dict, Any, Optional, List
import json

from langchain.text_splitter import RecursiveCharacterTextSplitter

# For POC, we'll use simple text-based search instead of embeddings
# In production, you could use Ollama's embedding capabilities or sentence-transformers


class VectorStore:
    def __init__(self):
        self.persist_directory = "./chroma_db"
        self.collection_name = "invoices"
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
        except:
            self.collection = self.client.create_collection(name=self.collection_name)
        
        # Text splitter for chunking
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    def store_invoice(self, invoice_id: str, text: str, extracted_data: Dict[str, Any]):
        """
        Store invoice text and extracted data in vector database.
        """
        try:
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            # Create metadata for each chunk
            metadatas = [
                {
                    "invoice_id": invoice_id,
                    "chunk_index": str(i),
                    "source": "invoice_text"
                }
                for i in range(len(chunks))
            ]
            
            # Generate embeddings and store
            ids = [f"{invoice_id}_chunk_{i}" for i in range(len(chunks))]
            
            self.collection.add(
                ids=ids,
                documents=chunks,
                metadatas=metadatas
            )
            
            # Also store extracted data as a separate document
            extracted_text = json.dumps(extracted_data, indent=2)
            self.collection.add(
                ids=[f"{invoice_id}_extracted"],
                documents=[extracted_text],
                metadatas=[{
                    "invoice_id": invoice_id,
                    "source": "extracted_data"
                }]
            )
            
        except Exception as e:
            print(f"Error storing invoice: {e}")
            raise
    
    def get_invoice(self, invoice_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve invoice data by ID.
        """
        try:
            results = self.collection.get(
                where={"invoice_id": invoice_id},
                include=["documents", "metadatas"]
            )
            
            if not results["documents"]:
                return None
            
            # Find extracted data
            for i, metadata in enumerate(results["metadatas"]):
                if metadata.get("source") == "extracted_data":
                    try:
                        return json.loads(results["documents"][i])
                    except:
                        pass
            
            return None
        except Exception as e:
            print(f"Error retrieving invoice: {e}")
            return None
    
    def search(self, invoice_id: str, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search for relevant chunks in an invoice using simple text matching.
        For POC, we use basic text search instead of embeddings.
        """
        try:
            # Get all documents for this invoice
            results = self.collection.get(
                where={"invoice_id": invoice_id},
                include=["documents", "metadatas"]
            )
            
            if not results["documents"]:
                return []
            
            # Simple text-based search (case-insensitive)
            query_lower = query.lower()
            matches = []
            
            for i, doc in enumerate(results["documents"]):
                if query_lower in doc.lower():
                    matches.append({
                        "document": doc,
                        "metadata": results["metadatas"][i] if i < len(results["metadatas"]) else {},
                        "distance": 0.0  # Simple match, no distance calculation
                    })
            
            # Return top_k matches
            return matches[:top_k]
        except Exception as e:
            print(f"Error searching: {e}")
            return []



