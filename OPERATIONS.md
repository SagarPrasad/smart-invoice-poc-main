# Operations Guide - Service Management & Logs

Quick reference for managing services, checking logs, and troubleshooting.

## Table of Contents
- [Services & Ports](#services--ports)
- [Service Management](#service-management)
- [Resource Monitoring](#resource-monitoring)
- [Viewing Logs](#viewing-logs)
- [Checking Service Status](#checking-service-status)
- [Common Operations](#common-operations)
- [Error Detection](#error-detection)
- [Debugging Commands](#debugging-commands)

---

## Services & Ports

### Overview

The Smart Invoice POC consists of three services running on different ports:

| Port | Service | Description | URL | Container Name |
|------|---------|-------------|-----|----------------|
| **3000** | Frontend | Next.js web application (React) | http://localhost:3000 | `smart-invoice-frontend` |
| **8000** | Backend | FastAPI AI service (Python) | http://localhost:8000 | `smart-invoice-ai` |
| **11434** | Ollama | LLM inference server (Llama3) | http://localhost:11434 | `smart-invoice-ollama` |

### Service Details

#### Frontend (Port 3000)
- **Technology:** Next.js 14 (React)
- **Purpose:** User interface for invoice management
- **Access:** http://localhost:3000
- **Health Check:** `curl http://localhost:3000`
- **Container:** `smart-invoice-frontend`

#### Backend (Port 8000)
- **Technology:** FastAPI (Python 3.11)
- **Purpose:** API server for invoice processing, fraud detection, and workflow orchestration
- **Access:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Health Check:** `curl http://localhost:8000/health`
- **Container:** `smart-invoice-ai`

#### Ollama (Port 11434)
- **Technology:** Ollama runtime with Llama3 model
- **Purpose:** Local LLM inference for invoice generation and fraud detection
- **Access:** http://localhost:11434
- **Health Check:** `curl http://localhost:11434/api/tags`
- **Container:** `smart-invoice-ollama`

### Quick Access

**All Services:**
```bash
# Frontend
open http://localhost:3000

# Backend API
curl http://localhost:8000/health

# Backend API Docs
open http://localhost:8000/docs

# Ollama
curl http://localhost:11434/api/tags
```

---

## Service Management

### Start All Services
```bash
# Start in background (detached mode)
docker-compose up -d

# Start with logs visible
docker-compose up
```

### Stop All Services
```bash
# Stop services (keeps containers)
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove everything including volumes
docker-compose down -v
```

### Restart Services

**Restart All Services:**
```bash
docker-compose restart
```

**Restart Specific Service:**
```bash
# Restart backend
docker-compose restart ai-service

# Restart frontend
docker-compose restart frontend

# Restart Ollama
docker-compose restart ollama
```

**Full Restart (Stop + Start):**
```bash
docker-compose down
docker-compose up -d
```

**Rebuild and Restart:**
```bash
# Rebuild specific service
docker-compose build ai-service
docker-compose up -d ai-service

# Rebuild all services
docker-compose build
docker-compose up -d
```

---

## Resource Monitoring

### Quick Resource Check

**Use the monitoring script:**
```bash
# Run comprehensive resource monitoring
./monitor_resources.sh

# Or from project root
bash monitor_resources.sh
```

The script provides:
- System CPU, memory, and disk usage
- Docker container resource usage
- Port availability
- Service health checks
- Top resource-consuming processes
- Actionable recommendations

### Manual Resource Monitoring

#### System Resources

**CPU Usage:**
```bash
# Real-time CPU usage
top -l 1 | grep "CPU usage"

# Continuous monitoring (update every 2 seconds)
top -l 1 -s 2

# CPU info
sysctl -n hw.ncpu  # Number of CPU cores
sysctl -n machdep.cpu.brand_string  # CPU model
```

**Memory Usage:**
```bash
# Memory pressure (green/yellow/red indicator)
memory_pressure

# Detailed memory stats
vm_stat

# Human-readable memory breakdown
vm_stat | perl -ne '/page size of (\d+)/ and $size=$1; /Pages\s+([^:]+)[^\d]+(\d+)/ and printf("%-16s % 16.2f Mi\n", "$1:", $2 * $size / 1048576);'

# Total memory
sysctl hw.memsize
```

**Disk Usage:**
```bash
# Disk space
df -h

# Disk space for root partition
df -h / | tail -1

# Large files/directories (replace $HOME with your home directory if needed)
du -sh $HOME/* | sort -hr | head -20

# Docker disk usage
docker system df
```

#### Docker Container Resources

**Real-time Container Stats:**
```bash
# All containers (continuous)
docker stats

# All containers (one snapshot)
docker stats --no-stream

# Specific Smart Invoice containers
docker stats --no-stream smart-invoice-ollama smart-invoice-ai smart-invoice-frontend

# Formatted output
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"
```

**Per-Container Details:**
```bash
# Ollama container
docker stats --no-stream smart-invoice-ollama

# AI Service container
docker stats --no-stream smart-invoice-ai

# Frontend container
docker stats --no-stream smart-invoice-frontend
```

**Docker System Resources:**
```bash
# Docker disk usage
docker system df

# Detailed disk usage
docker system df -v

# Clean up unused resources
docker system prune  # Dry run first, then add -f to execute
```

#### Port Monitoring

**Check Port Usage:**
```bash
# Check all Smart Invoice ports
lsof -i :3000 -i :8000 -i :11434

# Check individual ports
lsof -i :3000  # Frontend
lsof -i :8000  # Backend
lsof -i :11434 # Ollama

# Find process using port
lsof -ti :8000  # Returns PID
```

**Network Connections:**
```bash
# Active connections
netstat -an | grep ESTABLISHED | wc -l

# Network I/O stats
nettop -d -l 1
```

#### Process Monitoring

**Top Processes:**
```bash
# Top CPU processes
top -l 1 | head -20

# Top memory processes
ps aux | sort -rk 4,4 | head -10

# Find specific process
ps aux | grep ollama
ps aux | grep python
ps aux | grep node
```

**Install htop (Better than top):**
```bash
# Install via Homebrew
brew install htop

# Use htop
htop
```

### Resource Thresholds & Recommendations

#### CPU Usage
- **Normal:** < 60%
- **Moderate:** 60-80% - Monitor closely
- **High:** > 80% - Consider:
  - Closing unnecessary applications
  - Reducing concurrent operations
  - Checking for runaway processes

#### Memory Usage
- **Normal:** > 20% free
- **Moderate:** 10-20% free - Monitor closely
- **Low:** < 10% free - Take action:
  - Close unused applications
  - Use smaller LLM model (llama3:8b instead of llama3:70b)
  - Restart Docker containers
  - Check for memory leaks

#### Disk Space
- **Normal:** < 80% used
- **Moderate:** 80-90% used - Monitor closely
- **Low:** > 90% used - Take action:
  - Clean Docker: `docker system prune -a`
  - Remove unused volumes: `docker volume prune`
  - Clean old log files
  - Remove unused Docker images

#### Ollama Memory Usage
- **Small model (llama3:8b):** ~4-6 GB
- **Medium model (llama3):** ~8-12 GB
- **Large model (llama3:70b):** ~40+ GB

**If Ollama uses > 8GB:**
- Consider switching to smaller model
- Restart Ollama container
- Check for memory leaks

### Continuous Monitoring

**Watch Resources (Update every 2 seconds):**
```bash
# System resources
watch -n 2 './monitor_resources.sh'

# Docker stats
watch -n 2 'docker stats --no-stream'

# Container logs
watch -n 2 'docker-compose logs --tail=20'
```

**Background Monitoring:**
```bash
# Run monitoring script every 5 minutes, log to file
while true; do
    echo "=== $(date) ===" >> resource_monitor.log
    ./monitor_resources.sh >> resource_monitor.log 2>&1
    echo "" >> resource_monitor.log
    sleep 300  # 5 minutes
done
```

### Quick Health Check

**One-liner resource check:**
```bash
echo "CPU: $(top -l 1 | grep 'CPU usage' | awk '{print $3}') | Memory: $(vm_stat | grep 'Pages free' | awk '{print $3}' | sed 's/\.//') pages | Disk: $(df -h / | tail -1 | awk '{print $5}')"
```

**Docker health snapshot:**
```bash
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" smart-invoice-ollama smart-invoice-ai smart-invoice-frontend
```

### Troubleshooting High Resource Usage

**If CPU is high:**
1. Check top processes: `ps aux | sort -rk 3,3 | head -10`
2. Check Docker containers: `docker stats --no-stream`
3. Restart problematic service: `docker-compose restart <service>`

**If Memory is low:**
1. Check memory pressure: `memory_pressure`
2. Check Docker memory: `docker stats --no-stream`
3. Check Ollama model size: `docker exec smart-invoice-ollama ollama list`
4. Consider smaller model or restart containers

**If Disk is full:**
1. Check Docker usage: `docker system df`
2. Clean Docker: `docker system prune -a --volumes` (⚠️ removes unused images/volumes)
3. Check log files: `du -sh ai-service/logs/*`
4. Clean old logs if needed

---

## Viewing Logs

### All Services Logs
```bash
# Follow all logs (live)
docker-compose logs -f

# Last 100 lines of all logs
docker-compose logs --tail=100

# Logs with timestamps
docker-compose logs -f --timestamps
```

### Specific Service Logs

**Backend (AI Service) Logs:**
```bash
# Follow backend logs
docker-compose logs -f ai-service

# Last 50 lines
docker-compose logs --tail=50 ai-service

# Search for errors
docker-compose logs ai-service | grep -i error

# Search for specific text
docker-compose logs ai-service | grep "invoice"
```

**Frontend Logs:**
```bash
# Follow frontend logs
docker-compose logs -f frontend

# Last 50 lines
docker-compose logs --tail=50 frontend
```

**Ollama Logs:**
```bash
# Follow Ollama logs
docker-compose logs -f ollama

# Check if model is loaded
docker-compose logs ollama | grep -i model
```

### Log Filtering

**Find Errors:**
```bash
# Errors in all services
docker-compose logs | grep -i error

# Errors in backend only
docker-compose logs ai-service | grep -i error

# Errors with context (5 lines before/after)
docker-compose logs ai-service | grep -i -A 5 -B 5 error
```

**Find Specific Patterns:**
```bash
# Find "invoice" mentions
docker-compose logs | grep -i invoice

# Find workflow events
docker-compose logs ai-service | grep workflow

# Find fraud detection
docker-compose logs ai-service | grep fraud

# Find Ollama connection issues
docker-compose logs ai-service | grep -i ollama
```

**Time-based Logs:**
```bash
# Logs since specific time
docker-compose logs --since 10m ai-service

# Logs between times
docker-compose logs --since 2024-01-15T10:00:00 --until 2024-01-15T11:00:00 ai-service
```

---

## Checking Service Status

### Container Status
```bash
# List all containers and their status
docker-compose ps

# Detailed status
docker ps

# Show only running containers
docker ps --filter "status=running"
```

### Port Conflict Detection

**Check if ports are already in use:**
```bash
# Check all three ports at once
lsof -i :3000 -i :8000 -i :11434

# Or check each port individually
lsof -i :3000  # Frontend port
lsof -i :8000  # Backend port
lsof -i :11434 # Ollama port
```

**Alternative commands (if lsof not available):**
```bash
# Using netstat (Linux)
netstat -tuln | grep -E ':(3000|8000|11434)'

# Using ss (Linux, modern alternative)
ss -tuln | grep -E ':(3000|8000|11434)'

# Using PowerShell (Windows)
netstat -ano | findstr "3000 8000 11434"
```

**Quick port availability check:**
```bash
# Test if ports are accessible (should fail if port is free)
curl http://localhost:3000 2>/dev/null && echo "Port 3000 in use" || echo "Port 3000 available"
curl http://localhost:8000/health 2>/dev/null && echo "Port 8000 in use" || echo "Port 8000 available"
curl http://localhost:11434/api/tags 2>/dev/null && echo "Port 11434 in use" || echo "Port 11434 available"
```

**Find what's using a specific port:**
```bash
# Find process using port 3000
lsof -i :3000 | grep LISTEN

# Find process ID (PID) using port
lsof -ti :3000

# Kill process using port (use with caution!)
# kill -9 $(lsof -ti :3000)
```

### Service Health

**Check Backend Health:**
```bash
# Health check endpoint
curl http://localhost:8000/health

# Should return: {"status": "healthy"}
```

**Check Frontend:**
```bash
# Frontend accessibility
curl http://localhost:3000

# Should return HTML
```

**Check Ollama:**
```bash
# Ollama API
curl http://localhost:11434/api/tags

# Check if model is available
docker exec smart-invoice-ollama ollama list
```

### Resource Usage
```bash
# Real-time resource usage
docker stats

# Resource usage for specific containers
docker stats smart-invoice-ai smart-invoice-frontend smart-invoice-ollama
```

---

## Common Operations

### Access Container Shell

**Backend Container:**
```bash
# Access Python backend container
docker exec -it smart-invoice-ai bash

# Run Python commands
docker exec -it smart-invoice-ai python -c "from workflows.invoice_flow import InvoiceWorkflow; print('OK')"
```

**Frontend Container:**
```bash
# Access frontend container
docker exec -it smart-invoice-frontend sh

# Check Node version
docker exec smart-invoice-frontend node --version
```

**Ollama Container:**
```bash
# Access Ollama container
docker exec -it smart-invoice-ollama sh

# List models
docker exec smart-invoice-ollama ollama list

# Pull model
docker exec -it smart-invoice-ollama ollama pull llama3
```

### View Application Logs (Inside Container)

**Backend Application Logs:**
```bash
# View log files
docker exec smart-invoice-ai ls -la /app/logs

# View today's log
docker exec smart-invoice-ai cat /app/logs/$(date +%Y-%m-%d).jsonl

# Tail log file
docker exec smart-invoice-ai tail -f /app/logs/$(date +%Y-%m-%d).jsonl
```

### Check Data Files

**View Invoices:**
```bash
# View invoices.json
docker exec smart-invoice-ai cat /app/data/invoices.json | jq

# Count invoices
docker exec smart-invoice-ai cat /app/data/invoices.json | jq '. | length'
```

**View Events:**
```bash
# View events.json
docker exec smart-invoice-ai cat /app/data/events.json | jq
```

---

## Error Detection & Troubleshooting

### Quick Fix: Use Setup Script

**If you're experiencing issues, try the automated setup script first:**

```bash
./setup.sh
```

This script can automatically fix many common issues.

### Common Error Messages & Quick Fixes

#### Error: "Cannot connect to Docker daemon"

**Exact Error Text:**
```
Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?
```

**Quick Fix:**
```bash
# macOS: Start Docker Desktop
open -a Docker

# Wait 30-60 seconds, then verify
docker info

# If still failing, restart Docker Desktop
```

**Alternative:** Use `./setup.sh` which checks Docker automatically.

---

#### Error: "Port already in use"

**Exact Error Text:**
```
Error: bind: address already in use
or
Ports are not available: exposing port TCP 0.0.0.0:8000 -> 0.0.0.0:0: listen tcp 0.0.0.0:8000: bind: address already in use
```

**Quick Fix:**
```bash
# Find what's using the port
lsof -i :3000  # Frontend
lsof -i :8000  # Backend
lsof -i :11434 # Ollama

# Kill the process (replace <PID> with actual process ID)
kill -9 <PID>

# Or stop conflicting containers
docker-compose down
```

**Alternative:** Use `./setup.sh` which checks port availability.

---

#### Error: "model not found" or "model unavailable"

**Exact Error Text:**
```
Error: model 'llama3' not found, try pulling it first
or
Error: model unavailable
or
404 model does not exist
```

**Quick Fix:**
```bash
# Check if model is available
docker exec smart-invoice-ollama ollama list

# If not found, pull it
docker exec -it smart-invoice-ollama ollama pull llama3

# Verify
docker exec smart-invoice-ollama ollama list | grep llama3
```

**Alternative:** Use `./setup.sh` which automatically pulls the model.

---

#### Error: "Connection refused" to Ollama

**Exact Error Text:**
```
Connection refused
or
Failed to connect to Ollama
or
HTTPConnectionPool(host='localhost', port=11434): Max retries exceeded
```

**Quick Fix:**
```bash
# Check if Ollama container is running
docker-compose ps | grep ollama

# Check Ollama logs
docker-compose logs ollama

# Restart Ollama
docker-compose restart ollama

# Wait 30 seconds, then test
curl http://localhost:11434/api/tags
```

---

#### Error: "ModuleNotFoundError" or "No module named"

**Exact Error Text:**
```
ModuleNotFoundError: No module named 'langchain'
or
ImportError: cannot import name 'X' from 'Y'
```

**Quick Fix:**
```bash
# Rebuild the container to reinstall dependencies
docker-compose build ai-service
docker-compose up -d ai-service

# Or check if dependencies are installed
docker exec smart-invoice-ai pip list | grep langchain
```

---

#### Error: "500 Internal Server Error" from Backend

**Exact Error Text:**
```
500 Internal Server Error
or
{"detail": "Internal server error"}
```

**Quick Fix:**
```bash
# Check backend logs for specific error
docker-compose logs --tail=50 ai-service | grep -i error

# Common causes:
# 1. Ollama not running - restart it
docker-compose restart ollama

# 2. Model not available - pull it
docker exec -it smart-invoice-ollama ollama pull llama3

# 3. Restart backend
docker-compose restart ai-service
```

---

#### Error: Frontend shows "Failed to fetch" or "Network Error"

**Exact Error Text:**
```
Failed to fetch
or
NetworkError when attempting to fetch resource
or
ERR_CONNECTION_REFUSED
```

**Quick Fix:**
```bash
# Check if backend is running
curl http://localhost:8000/health

# If not responding, check logs
docker-compose logs ai-service

# Restart backend
docker-compose restart ai-service

# Check frontend logs
docker-compose logs frontend
```

---

### Common Error Patterns

**1. Connection Errors:**
```bash
# Check for connection errors
docker-compose logs | grep -i "connection\|connect\|refused\|timeout"
```

**2. Ollama Errors:**
```bash
# Ollama connection issues
docker-compose logs ai-service | grep -i "ollama\|llama\|model"

# Check if Ollama is responding
docker exec smart-invoice-ollama ollama list
```

**⚠️ Common Issue: Model Not Found (Docker vs Local Mismatch)**

**Symptom:** Errors like "model not found", "model unavailable", or "model does not exist"

**Cause:** Pulled model in wrong location (Docker vs local Ollama)

**Quick Check:**
```bash
# Check where Ollama is running
docker ps | grep ollama

# If you see "smart-invoice-ollama" → Ollama is in Docker
# If not → Ollama is running locally
```

**Fix:**
- **If Ollama is in Docker:** Pull model using Docker command
  ```bash
  docker exec -it smart-invoice-ollama ollama pull <model-name>
  ```
- **If Ollama is local:** Pull model using local command
  ```bash
  ollama pull <model-name>
  ```

**Why this matters:** Models pulled locally won't be available to Docker Ollama (and vice versa). Always match your pull method to where Ollama is running.

**Verify fix:**
```bash
# Docker:
docker exec smart-invoice-ollama ollama list

# Local:
ollama list
```

**3. Import Errors:**
```bash
# Python import errors
docker-compose logs ai-service | grep -i "import\|module\|no module"
```

**4. API Errors:**
```bash
# HTTP errors
docker-compose logs ai-service | grep -E "4[0-9]{2}|5[0-9]{2}"

# FastAPI errors
docker-compose logs ai-service | grep -i "exception\|traceback\|error"
```

**5. Frontend Errors:**
```bash
# Build errors
docker-compose logs frontend | grep -i "error\|failed\|build"

# Runtime errors
docker-compose logs frontend | grep -i "error\|exception"
```

### Quick Health Check Script

```bash
#!/bin/bash
echo "=== Service Health Check ==="
echo ""

echo "1. Container Status:"
docker-compose ps
echo ""

echo "2. Backend Health:"
curl -s http://localhost:8000/health || echo "❌ Backend not responding"
echo ""

echo "3. Frontend:"
curl -s -o /dev/null -w "Status: %{http_code}\n" http://localhost:3000 || echo "❌ Frontend not responding"
echo ""

echo "4. Ollama:"
docker exec smart-invoice-ollama ollama list 2>/dev/null || echo "❌ Ollama not responding"
echo ""

echo "5. Recent Errors:"
docker-compose logs --tail=50 | grep -i error | tail -5
```

---

## Debugging Commands

### Test API Endpoints

**Backend Endpoints:**
```bash
# Health check
curl http://localhost:8000/health

# Get invoices
curl http://localhost:8000/api/invoices | jq

# Get events
curl http://localhost:8000/api/events | jq

# Process invoice
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}' | jq

# Escalate invoice
curl -X POST http://localhost:8000/api/invoices/{invoice_id}/escalate | jq

# Get escalated invoices
curl http://localhost:8000/api/invoices/escalated/list | jq

# Get workflow graph
curl http://localhost:8000/api/workflow/graph | jq
```

### Monitor Real-time Activity

**Watch Logs:**
```bash
# Watch all logs
watch -n 2 'docker-compose logs --tail=20'

# Watch backend only
watch -n 2 'docker-compose logs --tail=20 ai-service'
```

**Monitor Resource Usage:**
```bash
# Watch container stats
watch -n 1 'docker stats --no-stream'
```

### Debug Specific Issues

**Backend Not Starting:**
```bash
# Check backend logs
docker-compose logs ai-service

# Check if port is in use
lsof -i :8000

# Try starting manually
docker-compose run --rm ai-service python main.py
```

**Frontend Not Starting:**
```bash
# Check frontend logs
docker-compose logs frontend

# Check if port is in use
lsof -i :3000

# Check Node modules
docker exec smart-invoice-frontend ls -la /app/node_modules
```

**Ollama Issues:**
```bash
# Check Ollama logs
docker-compose logs ollama

# Check if model is loaded
docker exec smart-invoice-ollama ollama list

# Test Ollama directly
curl http://localhost:11434/api/tags

# Check Ollama container resources
docker stats smart-invoice-ollama
```

**⚠️ Model Not Found Error:**

**Problem:** Model pulled but service can't find it

**Solution:** Match pull method to Ollama location
```bash
# 1. Check where Ollama is running
docker ps | grep ollama

# 2. Pull model in correct location:
#    If Docker → docker exec -it smart-invoice-ollama ollama pull <model>
#    If local → ollama pull <model>

# 3. Verify model is available
docker exec smart-invoice-ollama ollama list  # Docker
ollama list                                    # Local
```

**Remember:** Don't mix Docker and local commands - they use separate model storage!

---

## Log File Locations

### Inside Containers

**Backend:**
- Application logs: `/app/logs/YYYY-MM-DD.jsonl`
- Data files: `/app/data/invoices.json`, `/app/data/events.json`

**Frontend:**
- Build logs: Container stdout/stderr
- Next.js logs: Container stdout/stderr

**Ollama:**
- Model data: `/root/.ollama` (persisted in volume)
- Logs: Container stdout/stderr

### Access Log Files

```bash
# View today's application log
docker exec smart-invoice-ai cat /app/logs/$(date +%Y-%m-%d).jsonl | jq

# Search log file
docker exec smart-invoice-ai grep "workflow" /app/logs/$(date +%Y-%m-%d).jsonl

# Export logs to local file
docker-compose logs ai-service > backend_logs.txt
docker-compose logs frontend > frontend_logs.txt
docker-compose logs ollama > ollama_logs.txt
```

---

## Quick Reference Commands

### Most Used Commands

```bash
# Start everything
docker-compose up -d

# Monitor resources
./monitor_resources.sh

# View all logs
docker-compose logs -f

# Restart backend
docker-compose restart ai-service

# Check status
docker-compose ps

# Stop everything
docker-compose down

# View backend errors
docker-compose logs ai-service | grep -i error

# Check health
curl http://localhost:8000/health
```

### Emergency Commands

**Complete Reset:**
```bash
# Stop and remove everything
docker-compose down -v
docker system prune -f

# Rebuild and start
docker-compose build --no-cache
docker-compose up -d

# Pull model
docker exec -it smart-invoice-ollama ollama pull llama3
```

**Quick Restart:**
```bash
docker-compose restart
```

**View Recent Errors:**
```bash
docker-compose logs --tail=100 | grep -i error
```

---

## Log Analysis Tips

### Find Workflow Issues
```bash
# All workflow-related logs
docker-compose logs ai-service | grep workflow

# Workflow errors
docker-compose logs ai-service | grep -i "workflow.*error"

# Workflow completion
docker-compose logs ai-service | grep "workflow_completed"
```

### Find Invoice Processing Issues
```bash
# Invoice generation errors
docker-compose logs ai-service | grep -i "invoicing.*error"

# Fraud detection errors
docker-compose logs ai-service | grep -i "fraud.*error"

# All invoice-related events
docker-compose logs ai-service | grep -i invoice
```

### Monitor Performance
```bash
# Slow requests (if timing is logged)
docker-compose logs ai-service | grep -E "[0-9]{2,}s|[0-9]{2,}ms"

# High error rate
docker-compose logs ai-service | grep -i error | wc -l
```

---

## Troubleshooting Workflow

1. **Check Service Status:**
   ```bash
   docker-compose ps
   ```

2. **Check Logs for Errors:**
   ```bash
   docker-compose logs --tail=50 | grep -i error
   ```

3. **Verify Health Endpoints:**
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:3000
   ```

4. **Check Resource Usage:**
   ```bash
   docker stats --no-stream
   ```

5. **Restart Problematic Service:**
   ```bash
   docker-compose restart <service-name>
   ```

6. **If Still Failing, Full Restart:**
   ```bash
   docker-compose down
   docker-compose up -d
   ```

---

---

## Quick Reference

### Most Common Commands

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart ai-service

# Check status
docker-compose ps

# Run automated setup (fixes many issues)
./setup.sh
```

### Getting Help

1. **First**: Try `./setup.sh` - it fixes many common issues automatically
2. **Check Logs**: `docker-compose logs` shows what's happening
3. **See Error Messages Above**: Match your error to the Quick Fix sections
4. **Documentation**: 
   - [GETTING_STARTED.md](GETTING_STARTED.md) - First-time setup
   - [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md) - Detailed troubleshooting
   - [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md) - All documentation

---

**Last Updated**: 2024  
**For detailed troubleshooting, see**: [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md)  
**For documentation index, see**: [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)  
**For first-time setup, see**: [GETTING_STARTED.md](GETTING_STARTED.md)

