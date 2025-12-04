# Quick Start Guide

## First Time Setup

### 1. Ensure Docker is Running

**macOS**:
```bash
# Check if Docker is running
docker info

# If not running, start Docker Desktop
open -a Docker

# Wait 30-60 seconds for Docker to fully start
```

**Verify Docker is ready**:
```bash
docker info
# Should show Docker version and system info
```

### 2. Clean Start (Recommended for First Time)

```bash
# Use the cleanup script
./docker_cleanup.sh --rebuild
```

Or manually:
```bash
# Stop any existing containers
docker-compose down

# Rebuild images
docker-compose build

# Start services
docker-compose up -d
```

### 3. Pull Ollama Model

Wait 30 seconds for Ollama to start, then:
```bash
docker exec -it smart-invoice-ollama ollama pull llama3
```

This takes 5-10 minutes (4.7GB download).

### 4. Verify Everything Works

```bash
# Check all services are running
docker-compose ps

# Test backend
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000

# Or run automated tests
./test_suite.sh
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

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
docker-compose logs -f frontend
docker-compose logs -f ollama
```

### Restart a Service
```bash
docker-compose restart ai-service
```

---

## Clean Restart (When Things Go Wrong)

### Option 1: Use Cleanup Script (Easiest)
```bash
# Basic clean restart
./docker_cleanup.sh

# With rebuild
./docker_cleanup.sh --rebuild

# Deep clean (removes volumes - need to re-pull model)
./docker_cleanup.sh --remove-volumes --deep-clean --rebuild
```

### Option 2: Manual Clean Restart
```bash
# 1. Stop everything
docker-compose down

# 2. Remove containers and volumes
docker-compose down -v

# 3. Clean Docker system (optional)
docker system prune -f

# 4. Rebuild
docker-compose build

# 5. Start
docker-compose up -d

# 6. Pull model (if volumes were removed)
docker exec -it smart-invoice-ollama ollama pull llama3
```

---

## Common Commands

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f

# Restart all services
docker-compose restart

# Rebuild and restart
docker-compose up -d --build

# Stop everything
docker-compose down

# Remove everything including volumes
docker-compose down -v

# Check Ollama model
docker exec smart-invoice-ollama ollama list

# Pull Ollama model
docker exec -it smart-invoice-ollama ollama pull llama3

# Run tests
./test_suite.sh
```

---

## Troubleshooting Quick Fixes

### Docker Not Running
```bash
# macOS
open -a Docker
# Wait 30-60 seconds
docker info
```

### Port Already in Use
```bash
# Find what's using the port
lsof -i :3000  # or :8000, :11434

# Kill the process
kill -9 <PID>
```

### Containers Won't Start
```bash
# Check logs
docker-compose logs

# Restart
docker-compose restart
```

### Need to Start Fresh
```bash
./docker_cleanup.sh --remove-volumes --rebuild
```

See `DOCKER_TROUBLESHOOTING.md` for more details.

---

## Documentation

- **Getting Started**: [GETTING_STARTED.md](GETTING_STARTED.md) - First-time user guide
- **Main README**: [README.md](README.md) - Project overview and documentation hub
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture and use cases
- **Operations**: [OPERATIONS.md](OPERATIONS.md) - Service management and troubleshooting
- **Quick Commands**: [QUICK_COMMANDS.md](QUICK_COMMANDS.md) - Daily command reference
- **Security**: [SECURITY.md](SECURITY.md) - Security guidelines
- **Documentation Index**: [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) - Complete documentation navigation

