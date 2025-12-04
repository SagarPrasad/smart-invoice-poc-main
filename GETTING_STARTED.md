# Getting Started with Smart Invoice POC

Welcome! This guide will help you get the Smart Invoice POC up and running in minutes.

## System Requirements

Before setting up, ensure your system meets these minimum requirements:

### Minimum Requirements
- **CPU**: 2 cores (4+ recommended for better performance)
- **RAM**: 8GB (16GB recommended)
  - Docker Desktop: ~2GB
  - Ollama + Llama3 model: ~4-6GB when loaded
  - Application services: ~1GB
- **Storage**: 15GB free disk space
  - Docker Desktop: ~3GB
  - Ollama model: ~4.7GB
  - Docker images and containers: ~3-5GB
  - Application code and data: ~1GB
- **Internet**: Moderate speed (5-10 Mbps) for initial model download
  - Model download (~4.7GB) takes 5-10 minutes on moderate connection

### Recommended Requirements
- **CPU**: 4+ cores
- **RAM**: 16GB
- **Storage**: 20GB+ free space
- **Internet**: 10+ Mbps for faster model download

### Important: Choose One Installation Method

⚠️ **Do NOT mix Docker and local installation** - This can cause conflicts:
- **Port conflicts**: Both methods use the same ports (3000, 8000, 11434)
- **Model storage conflicts**: Docker and local Ollama use separate model storage
- **Configuration conflicts**: Different environment setups can interfere

**Best Practice**: 
- **Use Docker** (recommended) - Everything runs in containers, isolated and consistent
- **OR use local installation** - Only if you prefer running services directly on your host

If you've previously used one method and want to switch:
1. Stop all services from the previous method
2. Clean up any running processes
3. Follow the setup guide for your chosen method from scratch

## Quick Setup (Recommended)

The easiest way to get started is using our automated setup script:

```bash
./setup.sh
```

This script will:
- ✅ Check all prerequisites (Docker, ports, etc.)
- ✅ Start all services automatically
- ✅ Download and configure the Ollama model
- ✅ Verify everything is working
- ✅ Provide next steps

**That's it!** The script handles everything for you.

---

## Manual Setup

If you prefer to set up manually or the script encounters issues, follow these steps:

### Prerequisites

Before you begin, ensure you have:

- **Docker Desktop** installed and running
  - macOS: Download from [docker.com](https://www.docker.com/get-started)
  - Verify: `docker info` should show Docker version
- **Docker Compose** (usually included with Docker Desktop)
  - Verify: `docker-compose --version` or `docker compose version`

### Step 1: Start Services

```bash
# Start all services in the background
docker-compose up -d
```

Wait about 30 seconds for services to initialize.

### Step 2: Pull Ollama Model

The AI service requires the Llama3 model. Pull it now:

```bash
# Wait for Ollama to be ready (about 30 seconds after starting)
docker exec -it smart-invoice-ollama ollama pull llama3
```

**Note:** This download is ~4.7GB and takes 5-10 minutes depending on your internet connection. You only need to do this once.

### Step 3: Verify Setup

Check that everything is working:

```bash
# Check service status
docker-compose ps

# Test backend
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

### Step 4: Access the Application

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## First Steps

### 1. Process Your First Invoice

1. Open http://localhost:3000 in your browser
2. Click "Process Invoice" button
3. The system will:
   - Generate an invoice from a billable event
   - Analyze it for fraud indicators
   - Make an approval decision
   - Display the results

### 2. Explore the Dashboard

- **Dashboard**: View all invoices in a table
- **Flagged**: See high-risk invoices
- **Pending**: Review invoices awaiting approval
- **Detail View**: Click any invoice to see full details and audit trail

### 3. Try the API

Visit http://localhost:8000/docs to explore the interactive API documentation.

---

## Common Issues & Quick Fixes

### Issue: "Cannot connect to Docker daemon"

**Quick Fix:**
```bash
# macOS: Start Docker Desktop
open -a Docker

# Wait 30-60 seconds, then verify
docker info
```

### Issue: Port already in use

**Quick Fix:**
```bash
# Find what's using the port
lsof -i :3000  # or :8000, :11434

# Stop the conflicting service or use setup script
./setup.sh
```

### Issue: Model not found

**Quick Fix:**
```bash
# Pull the model
docker exec -it smart-invoice-ollama ollama pull llama3

# Verify it's available
docker exec smart-invoice-ollama ollama list
```

### Issue: Services won't start

**Quick Fix:**
```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Or use cleanup script
./docker_cleanup.sh --rebuild
```

### Issue: Backend returns errors

**Quick Fix:**
```bash
# Check backend logs
docker-compose logs ai-service

# Verify Ollama is running
docker exec smart-invoice-ollama ollama list

# Restart backend
docker-compose restart ai-service
```

---

## Daily Usage

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f ai-service
```

### Restart a Service
```bash
docker-compose restart ai-service
```

---

## Next Steps

- **Learn the Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Operations Guide**: See [OPERATIONS.md](OPERATIONS.md) for detailed commands
- **API Reference**: Visit http://localhost:8000/docs
- **Troubleshooting**: See [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md)

---

## Need Help?

1. **Check Documentation**: Start with [README.md](README.md) for overview
2. **Operations Guide**: [OPERATIONS.md](OPERATIONS.md) has detailed troubleshooting
3. **Run Setup Script**: `./setup.sh` can fix many common issues
4. **Check Logs**: `docker-compose logs` shows what's happening

---

## What's Next?

Once you have the system running:

1. **Process Invoices**: Use the frontend to process billable events
2. **Explore Fraud Detection**: See how the AI analyzes invoices
3. **Review Audit Trails**: Check the detailed trace logs
4. **Try the API**: Use the interactive docs at /docs
5. **Read the Architecture**: Understand how agents and workflows work

Welcome to Smart Invoice POC! 🚀

