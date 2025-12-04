#!/usr/bin/env python3
"""
Verification script to check if all required packages are installed correctly.
Run this after installing requirements.txt to verify your setup.
"""

import sys

def check_import(module_name, import_statement):
    """Check if a module can be imported."""
    try:
        exec(import_statement)
        print(f"✓ {module_name} - OK")
        return True
    except ImportError as e:
        print(f"✗ {module_name} - FAILED: {e}")
        return False
    except Exception as e:
        print(f"✗ {module_name} - ERROR: {e}")
        return False

def main():
    print("Checking required imports...\n")
    
    checks = [
        ("FastAPI", "from fastapi import FastAPI"),
        ("Uvicorn", "import uvicorn"),
        ("Pydantic", "from pydantic import BaseModel"),
        ("LangChain", "import langchain"),
        ("LangChain Community", "from langchain_community.llms import Ollama"),
        ("LangChain Prompts", "from langchain.prompts import PromptTemplate"),
        ("LangGraph", "from langgraph.graph import StateGraph, END"),
        ("ChromaDB", "import chromadb"),
        ("Python-dotenv", "from dotenv import load_dotenv"),
    ]
    
    results = []
    for name, import_stmt in checks:
        results.append(check_import(name, import_stmt))
    
    print("\n" + "="*50)
    if all(results):
        print("✓ All imports successful! Your environment is set up correctly.")
        print("\nIf you still see yellow lines in your IDE:")
        print("1. Make sure your IDE is using the correct Python interpreter")
        print("2. In VS Code/Cursor: Cmd+Shift+P -> 'Python: Select Interpreter'")
        print("3. Choose the interpreter from your venv folder")
        return 0
    else:
        print("✗ Some imports failed. Please install missing packages:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())

