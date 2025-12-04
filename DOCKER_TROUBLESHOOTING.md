# Docker Troubleshooting Guide

## Quick Fix: Docker Not Running

### macOS

**Option 1: Start Docker Desktop**
```bash
# Open Docker Desktop application
open -a Docker

# Wait 30-60 seconds for it to start
# Then verify:
docker info
```

**Option 2: Use the cleanup script**
```bash
./docker_cleanup.sh
```

### Linux

```bash
# Start Docker service
sudo systemctl start docker

# Enable Docker to start on boot
sudo systemctl enable docker

# Verify
sudo docker info
```

### Windows

1. Open Docker Desktop from Start Menu
2. Wait for it to start (whale icon in system tray)
3. Verify: Open PowerShell and run `docker info`

---

## Clean Restart Procedure

### Step 1: Stop Everything

```bash
# Stop all containers
docker-compose down

# Or force stop
docker-compose down --remove-orphans
```

### Step 2: Clean Up (Optional)

**Basic Cleanup** (keeps volumes):
```bash
# Remove containers and networks
docker-compose down

# Remove unused images
docker image prune -f
```

**Deep Cleanup** (removes volumes - you'll need to re-pull Ollama model):
```bash
# Remove everything including volumes
docker-compose down -v

# Remove all unused Docker resources
docker system prune -a -f
```

### Step 3: Verify Docker is Running

```bash
# Check Docker status
docker info

# If error, start Docker Desktop (macOS)
open -a Docker
```

### Step 4: Restart Services

**Option A: Normal restart**
```bash
docker-compose up -d
```

**Option B: Clean rebuild**
```bash
# Rebuild images from scratch
docker-compose build --no-cache

# Start services
docker-compose up -d
```

**Option C: Use cleanup script**
```bash
# Basic restart
./docker_cleanup.sh

# With rebuild
./docker_cleanup.sh --rebuild

# Deep clean (removes volumes)
./docker_cleanup.sh --remove-volumes --deep-clean
```

---

## Common Issues and Solutions

### Issue 1: "Cannot connect to Docker daemon"

**Symptoms**:
```
Cannot connect to the Docker daemon at unix:///Users/abhi/.docker/run/docker.sock
```

**Solution**:
1. **macOS**: Open Docker Desktop application
   ```bash
   open -a Docker
   ```
2. Wait 30-60 seconds for Docker to fully start
3. Verify:
   ```bash
   docker info
   ```

**If Docker Desktop won't start**:
- Check if it's already running: Look for whale icon in menu bar
- Restart Docker Desktop: Quit and reopen
- Check system resources: Docker needs sufficient RAM/CPU
- Reinstall Docker Desktop if persistent issues

---

### Issue 2: Port Already in Use

**Symptoms**:
```
Error: Ports are not available: bind: address already in use
```

**Solution**:
```bash
# Find what's using the port (macOS/Linux)
lsof -i :3000  # or :8000, :11434

# Kill the process
kill -9 <PID>

# Or change ports in docker-compose.yml
```

---

### Issue 3: Containers Won't Start

**Symptoms**: Containers exit immediately or fail to start

**Solution**:
```bash
# Check logs
docker-compose logs

# Check specific service
docker-compose logs ai-service
docker-compose logs frontend
docker-compose logs ollama

# Restart specific service
docker-compose restart ai-service
```

---

### Issue 4: Ollama Model Not Found

**Symptoms**: Errors about missing llama3 model

**Solution**:
```bash
# Check if model is pulled
docker exec smart-invoice-ollama ollama list

# Pull the model
docker exec -it smart-invoice-ollama ollama pull llama3

# This takes 5-10 minutes (4.7GB download)
```

---

### Issue 5: Permission Denied Errors

**Symptoms**: Permission errors when accessing files

**Solution**:
```bash
# Fix file permissions (macOS/Linux)
chmod -R 755 ai-service/data
chmod -R 755 ai-service/logs

# Or run Docker with proper user mapping
```

---

### Issue 6: Out of Disk Space

**Symptoms**: Docker errors about disk space

**Solution**:
```bash
# Check disk usage
docker system df

# Clean up unused resources
docker system prune -a

# Remove unused volumes (careful - removes Ollama model)
docker volume prune
```

---

## Complete Clean Restart

### Full Cleanup and Restart

```bash
# 1. Stop everything
docker-compose down

# 2. Remove all containers, networks, and volumes
docker-compose down -v

# 3. Remove unused Docker resources
docker system prune -a -f

# 4. Verify Docker is running
docker info

# 5. Rebuild everything
docker-compose build --no-cache

# 6. Start services
docker-compose up -d

# 7. Wait 30 seconds, then pull model
sleep 30
docker exec -it smart-invoice-ollama ollama pull llama3
```

### Or Use the Script

```bash
# Basic clean restart
./docker_cleanup.sh --rebuild

# Deep clean (removes volumes - need to re-pull model)
./docker_cleanup.sh --remove-volumes --deep-clean --rebuild
```

---

## Verification Steps

After restart, verify everything is working:

### 1. Check Docker is Running
```bash
docker info
```

### 2. Check Containers are Running
```bash
docker-compose ps
```

Expected output:
```
NAME                    STATUS
smart-invoice-ollama    Up
smart-invoice-ai        Up
smart-invoice-frontend  Up
```

### 3. Check Services are Accessible
```bash
# Backend
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000

# Ollama
curl http://localhost:11434/api/tags
```

### 4. Check Ollama Model
```bash
docker exec smart-invoice-ollama ollama list
```

Should show `llama3` in the list.

### 5. Test Invoice Processing
```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

## Docker Desktop Settings (macOS)

If Docker Desktop keeps having issues:

1. **Open Docker Desktop**
2. **Go to Settings → General**
   - Ensure "Start Docker Desktop when you log in" is enabled
   - Check "Use Virtualization framework"
3. **Go to Settings → Resources**
   - Allocate at least 4GB RAM
   - Allocate at least 2 CPU cores
4. **Go to Settings → Docker Engine**
   - Ensure no conflicting settings

---

## Quick Reference Commands

```bash
# Start Docker Desktop (macOS)
open -a Docker

# Check Docker status
docker info

# Stop all services
docker-compose down

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f ai-service

# Restart a service
docker-compose restart ai-service

# Rebuild a service
docker-compose build ai-service
docker-compose up -d ai-service

# Remove everything
docker-compose down -v
docker system prune -a -f

# Check container status
docker ps

# Check all containers (including stopped)
docker ps -a

# Execute command in container
docker exec -it smart-invoice-ai bash
docker exec -it smart-invoice-ollama ollama list
```

---

## Emergency Reset

If nothing works, complete reset:

```bash
# 1. Stop Docker Desktop completely
#    (Quit from menu bar on macOS)

# 2. Remove all project containers and volumes
docker-compose down -v

# 3. Remove Docker images (optional)
docker rmi smart-invoice-poc-ai-service smart-invoice-poc-frontend

# 4. Restart Docker Desktop
open -a Docker

# 5. Wait for Docker to start (30-60 seconds)

# 6. Verify Docker is running
docker info

# 7. Rebuild and start
docker-compose build
docker-compose up -d

# 8. Pull model
docker exec -it smart-invoice-ollama ollama pull llama3
```

---

## Getting Help

If issues persist:

1. **Check Docker Desktop logs** (macOS):
   - Docker Desktop → Troubleshoot → View logs

2. **Check container logs**:
   ```bash
   docker-compose logs > docker_logs.txt
   ```

3. **Check system resources**:
   ```bash
   docker stats
   ```

4. **Verify Docker installation**:
```bash
docker --version
docker-compose --version
```

---

**Last Updated**: 2024

