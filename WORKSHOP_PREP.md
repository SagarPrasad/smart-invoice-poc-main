# Pre-Workshop Preparation

Welcome! This guide will help you prepare for the Smart Invoice POC workshop.

## Before the Workshop (Day 1)

### ✅ Required: Setup Only (30 minutes)

**Goal**: Get the application running on your machine before the workshop.

#### Step 1: Quick Overview (5 minutes)

Read **[README.md](README.md)** - Just the overview section to understand what this project is about.

**What to focus on:**
- What the system does (invoice generation + fraud detection)
- High-level architecture (Frontend, Backend, LLM)
- Tech stack overview

**Skip for now**: Detailed sections, API reference, troubleshooting

#### Step 2: Setup Instructions (10 minutes)

Read **[GETTING_STARTED.md](GETTING_STARTED.md)** - Follow the setup guide.

**What to do:**
1. Check prerequisites (Docker Desktop installed and running)
2. Run the automated setup: `./setup.sh`
3. Wait for services to start (about 30 seconds)
4. Wait for model download (5-10 minutes, ~4.7GB - only first time)

**If setup fails**: Check the "Common Issues & Quick Fixes" section in GETTING_STARTED.md

#### Step 3: Verify Setup Works (15 minutes)

**Test the application:**

1. **Check Frontend**: Open http://localhost:3000
   - Should see the home page
   - Click "Process Invoice" button
   - Wait 30-60 seconds for processing
   - Should see invoice result

2. **Check Backend**: 
   ```bash
   curl http://localhost:8000/health
   ```
   - Should return: `{"status":"healthy"}`

3. **Check Dashboard**: Navigate to http://localhost:3000/dashboard
   - Should see invoice table (may be empty initially)

**If something doesn't work:**
- Check [GETTING_STARTED.md](GETTING_STARTED.md) - Common Issues section
- Check [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md) - Docker-specific issues
- Try running `./setup.sh` again (it's safe to run multiple times)

### ✅ Success Criteria

You're ready for the workshop if:
- ✅ Frontend loads at http://localhost:3000
- ✅ Backend health check passes
- ✅ You can process at least one invoice successfully
- ✅ Dashboard page loads

### 📚 Optional: Quick Context (if you have extra time)

If you finish setup early and want more context:

- **Skim** the project structure in README.md (the directory tree)
- **Note** the key components: `frontend/`, `ai-service/`, `docker-compose.yml`
- **Understand** that this uses Docker containers (no need to install Python/Node locally)


### What to Bring

- ✅ Laptop with the application running
- ✅ Docker Desktop running
- ✅ Browser open to http://localhost:3000
- ✅ Terminal/command line ready
- ✅ Questions and curiosity!

---

## After the Workshop

### Reference Documentation

Now you can dive deep into the detailed documentation:

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Complete technical architecture reference
- **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** - All documentation organized
- **[TEST_CASES.md](TEST_CASES.md)** - Test scenarios
- **[OPERATIONS.md](OPERATIONS.md)** - Operations guide

### Next Steps

- Explore the codebase
- Try processing different invoices
- Experiment with the API endpoints
- Review the audit trail functionality
- Think about how to extend this pattern

---

## Troubleshooting

### Setup Issues

**Problem**: Docker not running
```bash
# macOS: Start Docker Desktop
open -a Docker

# Wait 30-60 seconds, then verify
docker info
```

**Problem**: Port already in use
```bash
# Find what's using the port
lsof -i :3000  # or :8000, :11434

# Stop conflicting services or use setup script
./setup.sh
```

**Problem**: Model not found
```bash
# Pull the model
docker exec -it smart-invoice-ollama ollama pull llama3

# Verify it's available
docker exec smart-invoice-ollama ollama list
```

**Problem**: Services won't start
```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Or use cleanup script
./docker_cleanup.sh --rebuild
```

### Still Having Issues?

1. Check [GETTING_STARTED.md](GETTING_STARTED.md) - Common Issues section
2. Check [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md) - Docker issues
3. Run `./setup.sh` again (it's idempotent and safe)
4. Check service logs: `docker-compose logs`

---

## Quick Reference

### Essential Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Check service status
docker-compose ps

# Restart a service
docker-compose restart ai-service
```

### Essential URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Questions?

If you have questions before the workshop:
- Review [GETTING_STARTED.md](GETTING_STARTED.md) first
- Check [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md) for Docker issues
- Save technical questions for the workshop Q&A

**Remember**: The goal is just to get it running. We'll cover the "why" and "how" during the presentation!

---

**See you at the workshop! 🚀**

