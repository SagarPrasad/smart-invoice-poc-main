"""
Centralized configuration for AI service.
All model settings and LLM parameters are defined here.

To change the model, update MODEL_NAME below or set OLLAMA_MODEL environment variable.

IMPORTANT: Models must be pulled manually before use!
====================================================
Ollama does NOT automatically download models. You must pull the model first:

  # If using Docker:
  docker exec -it smart-invoice-ollama ollama pull <model-name>
  
  # If using local Ollama:
  ollama pull <model-name>

Then verify the model is available:
  docker exec smart-invoice-ollama ollama list  # Docker
  ollama list                                    # Local

If you try to use a model that hasn't been pulled, you'll get an error when
the system tries to use it.

⚠️ CRITICAL: Restart service after changing config!
===================================================
After changing MODEL_NAME in this file, you MUST restart the service for changes
to take effect. The workflow caches agents at startup, so changes won't apply
until the service is restarted.

  # Docker:
  docker-compose restart ai-service
  
  # Or full restart:
  docker-compose down && docker-compose up -d
  
  # Local:
  # Stop uvicorn (Ctrl+C) and restart:
  uvicorn main:app --reload

Without restarting, the service will continue using the old model configuration.
"""
import os

# ============================================
# Model Configuration
# ============================================
# Change the model here to use a different one
# IMPORTANT: Make sure you've pulled this model in Ollama first!
# See instructions above or README.md for details.
MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3:8b")

# Alternative models you can use (must be pulled first):
# MODEL_NAME = "llama3:8b"      # Smaller, faster - Pull with: ollama pull llama3:8b
# MODEL_NAME = "llama3:70b"     # Larger, more capable - Pull with: ollama pull llama3:70b
# MODEL_NAME = "mistral"         # Alternative model - Pull with: ollama pull mistral
# MODEL_NAME = "codellama"       # Code-focused model - Pull with: ollama pull codellama

# ============================================
# Ollama Configuration
# ============================================
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434")

# ============================================
# LLM Parameters
# ============================================
# Parameters for invoice generation (InvoicingAgent, FraudAgent)
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "180"))  # seconds (increased for slower machines)
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))  # Lower = more deterministic

# Parameters for query service (can be different)
QUERY_SERVICE_TIMEOUT = int(os.getenv("QUERY_SERVICE_TIMEOUT", "120"))  # seconds

# Parameters for workflow service (can be different)
WORKFLOW_TIMEOUT = int(os.getenv("WORKFLOW_TIMEOUT", "120"))  # seconds

# ============================================
# Model-Specific Configurations
# ============================================
# You can add model-specific settings here
MODEL_CONFIGS = {
    "llama3": {
        "timeout": 180,
        "temperature": 0.1,
        "description": "Default model for invoice processing"
    },
    "llama3:8b": {
        "timeout": 45,
        "temperature": 0.1,
        "description": "Faster, smaller model"
    },
    "mistral": {
        "timeout": 60,
        "temperature": 0.2,
        "description": "Alternative model"
    }
}

# Get model-specific config if available, otherwise use defaults
def get_model_config():
    """Get configuration for the current model."""
    return MODEL_CONFIGS.get(MODEL_NAME, {
        "timeout": LLM_TIMEOUT,
        "temperature": LLM_TEMPERATURE,
        "description": "Custom model"
    })

