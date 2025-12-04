#!/bin/bash

# Smart Invoice POC - Resource Monitoring Script
# Monitors system resources, Docker containers, and service health

# Colors for output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Smart Invoice POC - Resource Monitoring Report      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# ============================================================================
# System Resources
# ============================================================================
echo -e "${GREEN}=== System Resources ===${NC}"
echo ""

# CPU Usage
echo -e "${BLUE}CPU Usage:${NC}"
CPU_USAGE=$(top -l 1 | grep "CPU usage" | awk '{print $3}' | sed 's/%//')
CPU_IDLE=$(top -l 1 | grep "CPU usage" | awk '{print $5}' | sed 's/%//')
CPU_NUM=$(echo "$CPU_USAGE" | sed 's/%//' | awk '{print int($1)}')
if [ "$CPU_NUM" -gt 80 ] 2>/dev/null; then
    echo -e "  ${RED}⚠️  High CPU Usage: ${CPU_USAGE}%${NC}"
elif [ "$CPU_NUM" -gt 60 ] 2>/dev/null; then
    echo -e "  ${YELLOW}⚡ Moderate CPU Usage: ${CPU_USAGE}%${NC}"
else
    echo -e "  ${GREEN}✓ CPU Usage: ${CPU_USAGE}% (Idle: ${CPU_IDLE}%)${NC}"
fi
echo ""

# Memory Usage
echo -e "${BLUE}Memory Status:${NC}"
MEMORY_PRESSURE=$(memory_pressure 2>/dev/null | grep "System-wide memory free percentage" | awk '{print $5}' | sed 's/%//')
if [ -z "$MEMORY_PRESSURE" ]; then
    # Fallback to vm_stat
    MEMORY_INFO=$(vm_stat | perl -ne '/page size of (\d+)/ and $size=$1; /Pages\s+([^:]+)[^\d]+(\d+)/ and printf("%-16s % 16.2f Mi\n", "$1:", $2 * $size / 1048576);')
    echo "$MEMORY_INFO" | head -5
else
    MEM_PRESSURE_NUM=$(echo "$MEMORY_PRESSURE" | sed 's/%//' | awk '{print int($1)}')
    if [ "$MEM_PRESSURE_NUM" -lt 10 ] 2>/dev/null; then
        echo -e "  ${RED}⚠️  Low Memory: ${MEMORY_PRESSURE}% free${NC}"
    elif [ "$MEM_PRESSURE_NUM" -lt 20 ] 2>/dev/null; then
        echo -e "  ${YELLOW}⚡ Moderate Memory: ${MEMORY_PRESSURE}% free${NC}"
    else
        echo -e "  ${GREEN}✓ Memory: ${MEMORY_PRESSURE}% free${NC}"
    fi
fi
echo ""

# Disk Space
echo -e "${BLUE}Disk Space:${NC}"
DISK_USAGE=$(df -h / | tail -1 | awk '{print $5}' | sed 's/%//')
DISK_AVAIL=$(df -h / | tail -1 | awk '{print $4}')
if [ "$DISK_USAGE" -gt 90 ]; then
    echo -e "  ${RED}⚠️  Low Disk Space: ${DISK_USAGE}% used (${DISK_AVAIL} available)${NC}"
elif [ "$DISK_USAGE" -gt 80 ]; then
    echo -e "  ${YELLOW}⚡ Moderate Disk Usage: ${DISK_USAGE}% used (${DISK_AVAIL} available)${NC}"
else
    echo -e "  ${GREEN}✓ Disk Usage: ${DISK_USAGE}% used (${DISK_AVAIL} available)${NC}"
fi
echo ""

# ============================================================================
# Docker Container Resources
# ============================================================================
echo -e "${GREEN}=== Docker Container Resources ===${NC}"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "  ${RED}❌ Docker is not running${NC}"
    echo ""
else
    # Check if containers exist
    if docker ps -a --format "{{.Names}}" | grep -q "smart-invoice"; then
        echo -e "${BLUE}Container Resource Usage:${NC}"
        docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" \
            smart-invoice-ollama smart-invoice-ai smart-invoice-frontend 2>/dev/null || \
            docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" \
            $(docker ps --format "{{.Names}}" | grep smart-invoice)
        echo ""
        
        # Detailed per-container stats
        echo -e "${BLUE}Per-Container Details:${NC}"
        for container in smart-invoice-ollama smart-invoice-ai smart-invoice-frontend; do
            if docker ps --format "{{.Names}}" | grep -q "^${container}$"; then
                CPU=$(docker stats --no-stream --format "{{.CPUPerc}}" $container | sed 's/%//')
                MEM=$(docker stats --no-stream --format "{{.MemUsage}}" $container)
                echo "  $container:"
                echo "    CPU: ${CPU}%"
                echo "    Memory: $MEM"
                
                # Check if Ollama is using too much memory
                if [ "$container" = "smart-invoice-ollama" ]; then
                    MEM_MB=$(echo $MEM | awk '{print $1}' | sed 's/MiB//')
                    if [ ! -z "$MEM_MB" ] && [ "$MEM_MB" -gt 8000 ]; then
                        echo -e "    ${YELLOW}⚠️  High memory usage (consider using smaller model)${NC}"
                    fi
                fi
                echo ""
            fi
        done
    else
        echo -e "  ${YELLOW}⚠️  No Smart Invoice containers found${NC}"
        echo "  Run: docker-compose up -d"
        echo ""
    fi
fi

# ============================================================================
# Port Usage
# ============================================================================
echo -e "${GREEN}=== Port Usage ===${NC}"
echo ""

check_port() {
    local port=$1
    local service=$2
    if lsof -i :$port > /dev/null 2>&1; then
        local process=$(lsof -i :$port | grep LISTEN | awk '{print $1}' | head -1)
        echo -e "  ${GREEN}✓ Port $port ($service): In use by $process${NC}"
    else
        echo -e "  ${YELLOW}⚠️  Port $port ($service): Not in use${NC}"
    fi
}

check_port 3000 "Frontend"
check_port 8000 "Backend"
check_port 11434 "Ollama"
echo ""

# ============================================================================
# Service Health
# ============================================================================
echo -e "${GREEN}=== Service Health ===${NC}"
echo ""

# Backend Health
echo -e "${BLUE}Backend (Port 8000):${NC}"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    HEALTH=$(curl -s http://localhost:8000/health | jq -r '.status' 2>/dev/null || echo "unknown")
    if [ "$HEALTH" = "healthy" ]; then
        echo -e "  ${GREEN}✓ Backend is healthy${NC}"
    else
        echo -e "  ${YELLOW}⚠️  Backend responded but status: $HEALTH${NC}"
    fi
else
    echo -e "  ${RED}❌ Backend is not responding${NC}"
fi
echo ""

# Frontend Health
echo -e "${BLUE}Frontend (Port 3000):${NC}"
if curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 | grep -q "200\|301\|302"; then
    echo -e "  ${GREEN}✓ Frontend is accessible${NC}"
else
    echo -e "  ${RED}❌ Frontend is not responding${NC}"
fi
echo ""

# Ollama Health
echo -e "${BLUE}Ollama (Port 11434):${NC}"
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    if docker exec smart-invoice-ollama ollama list > /dev/null 2>&1; then
        MODELS=$(docker exec smart-invoice-ollama ollama list 2>/dev/null | tail -n +2 | wc -l | tr -d ' ')
        echo -e "  ${GREEN}✓ Ollama is running (${MODELS} model(s) available)${NC}"
    else
        echo -e "  ${YELLOW}⚠️  Ollama is running but cannot list models${NC}"
    fi
else
    echo -e "  ${RED}❌ Ollama is not responding${NC}"
fi
echo ""

# ============================================================================
# Top Resource Consumers
# ============================================================================
echo -e "${GREEN}=== Top Resource Consumers ===${NC}"
echo ""

echo -e "${BLUE}Top 5 CPU Processes:${NC}"
ps aux | sort -rk 3,3 | head -6 | tail -5 | awk '{printf "  %-8s %6.1f%% %s\n", $1, $3, $11}'
echo ""

echo -e "${BLUE}Top 5 Memory Processes:${NC}"
ps aux | sort -rk 4,4 | head -6 | tail -5 | awk '{printf "  %-8s %6.1f%% %s\n", $1, $4, $11}'
echo ""

# ============================================================================
# Recommendations
# ============================================================================
echo -e "${GREEN}=== Recommendations ===${NC}"
echo ""

RECOMMENDATIONS=0

# Check CPU
CPU_USAGE_NUM=$(echo $CPU_USAGE | sed 's/%//' | awk '{print int($1)}')
if [ "$CPU_USAGE_NUM" -gt 80 ] 2>/dev/null; then
    echo -e "  ${YELLOW}• High CPU usage detected. Consider:${NC}"
    echo "    - Closing unnecessary applications"
    echo "    - Reducing concurrent invoice processing"
    RECOMMENDATIONS=$((RECOMMENDATIONS + 1))
fi

# Check Memory
if [ ! -z "$MEMORY_PRESSURE" ]; then
    MEM_PRESSURE_NUM=$(echo "$MEMORY_PRESSURE" | sed 's/%//' | awk '{print int($1)}')
    if [ "$MEM_PRESSURE_NUM" -lt 10 ] 2>/dev/null; then
        echo -e "  ${YELLOW}• Low memory detected. Consider:${NC}"
        echo "    - Closing unused applications"
        echo "    - Using a smaller LLM model (e.g., llama3:8b instead of llama3:70b)"
        echo "    - Restarting Docker containers"
        RECOMMENDATIONS=$((RECOMMENDATIONS + 1))
    fi
fi

# Check Disk
if [ "$DISK_USAGE" -gt 90 ]; then
    echo -e "  ${YELLOW}• Low disk space detected. Consider:${NC}"
    echo "    - Cleaning up Docker images: docker system prune -a"
    echo "    - Removing unused volumes: docker volume prune"
    echo "    - Cleaning old log files"
    RECOMMENDATIONS=$((RECOMMENDATIONS + 1))
fi

# Check Ollama memory
if docker ps --format "{{.Names}}" | grep -q "^smart-invoice-ollama$"; then
    OLLAMA_MEM=$(docker stats --no-stream --format "{{.MemUsage}}" smart-invoice-ollama 2>/dev/null | awk '{print $1}' | sed 's/MiB//')
    if [ ! -z "$OLLAMA_MEM" ] && [ "$OLLAMA_MEM" -gt 8000 ]; then
        echo -e "  ${YELLOW}• Ollama using high memory (${OLLAMA_MEM}MB). Consider:${NC}"
        echo "    - Using a smaller model: llama3:8b instead of llama3:70b"
        echo "    - Restarting Ollama container"
        RECOMMENDATIONS=$((RECOMMENDATIONS + 1))
    fi
fi

if [ $RECOMMENDATIONS -eq 0 ]; then
    echo -e "  ${GREEN}✓ All systems operating within normal parameters${NC}"
fi

echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}Report generated: $(date)${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"

