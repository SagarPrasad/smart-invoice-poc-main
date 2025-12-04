# Quick Commands Reference

Essential commands for daily operations.

## 🚀 Start/Stop Services

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart ai-service
```

## 📋 View Logs

```bash
# All services (live)
docker-compose logs -f

# Backend only
docker-compose logs -f ai-service

# Last 50 lines
docker-compose logs --tail=50 ai-service

# Find errors
docker-compose logs | grep -i error
```

## 🔍 Check Status

```bash
# Container status
docker-compose ps

# Backend health
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000

# Ollama models
docker exec smart-invoice-ollama ollama list
```

## 🐛 Common Debugging

```bash
# View recent errors
docker-compose logs --tail=100 | grep -i error

# Backend logs
docker-compose logs -f ai-service

# Check ports
lsof -i :8000
lsof -i :3000
lsof -i :11434

# Resource usage
docker stats

# Test escalation
curl -X POST http://localhost:8000/api/invoices/{invoice_id}/escalate | jq
```

## 🔄 Restart Workflow

```bash
# Quick restart
docker-compose restart

# Full restart
docker-compose down && docker-compose up -d

# Rebuild and restart
docker-compose build && docker-compose up -d
```

## 📊 Application Logs

```bash
# View today's log file
docker exec smart-invoice-ai cat /app/logs/$(date +%Y-%m-%d).jsonl | jq

# Search logs
docker exec smart-invoice-ai grep "workflow" /app/logs/$(date +%Y-%m-%d).jsonl
```

## 🆘 Emergency

```bash
# Complete reset
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
docker exec -it smart-invoice-ollama ollama pull llama3
```

---

**For detailed operations guide, see**: `OPERATIONS.md`  
**For documentation index, see**: `DOCUMENTATION_INDEX.md`

