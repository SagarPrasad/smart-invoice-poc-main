#!/bin/bash

# Smart Invoice POC - Automated Setup Script
# This script checks prerequisites, starts services, downloads dependencies, and verifies setup

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
OLLAMA_MODEL="llama3"
OLLAMA_WAIT_TIME=30
HEALTH_CHECK_RETRIES=5
HEALTH_CHECK_DELAY=5

# Helper functions
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_header() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
check_prerequisites() {
    print_header "Checking Prerequisites"
    
    local missing=0
    
    # Check Docker
    if command_exists docker; then
        print_success "Docker is installed"
        if docker info >/dev/null 2>&1; then
            print_success "Docker is running"
        else
            print_error "Docker is installed but not running"
            print_info "Please start Docker Desktop and wait 30-60 seconds"
            missing=1
        fi
    else
        print_error "Docker is not installed"
        print_info "Please install Docker from https://www.docker.com/get-started"
        missing=1
    fi
    
    # Check Docker Compose
    if command_exists docker-compose || docker compose version >/dev/null 2>&1; then
        print_success "Docker Compose is available"
    else
        print_error "Docker Compose is not available"
        print_info "Please install Docker Compose"
        missing=1
    fi
    
    # Check if ports are available
    check_port() {
        local port=$1
        local service=$2
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            print_warning "Port $port is already in use (may be from existing $service)"
        else
            print_success "Port $port is available"
        fi
    }
    
    check_port 3000 "Frontend"
    check_port 8000 "Backend"
    check_port 11434 "Ollama"
    
    if [ $missing -eq 1 ]; then
        print_error "Prerequisites check failed. Please fix the issues above and run again."
        exit 1
    fi
    
    print_success "All prerequisites met"
}

# Start services
start_services() {
    print_header "Starting Services"
    
    print_info "Starting Docker Compose services..."
    if docker-compose up -d 2>&1 | grep -q "error\|Error\|ERROR"; then
        print_error "Failed to start services"
        print_info "Trying with 'docker compose' (without hyphen)..."
        docker compose up -d
    fi
    
    print_success "Services started"
    print_info "Waiting $OLLAMA_WAIT_TIME seconds for services to initialize..."
    sleep $OLLAMA_WAIT_TIME
}

# Check service health
check_service_health() {
    print_header "Checking Service Health"
    
    local all_healthy=1
    
    # Check Frontend
    print_info "Checking Frontend (port 3000)..."
    if curl -s -f http://localhost:3000 >/dev/null 2>&1; then
        print_success "Frontend is healthy"
    else
        print_warning "Frontend not responding yet (may still be starting)"
        all_healthy=0
    fi
    
    # Check Backend
    print_info "Checking Backend (port 8000)..."
    local backend_healthy=0
    for i in $(seq 1 $HEALTH_CHECK_RETRIES); do
        if curl -s -f http://localhost:8000/health >/dev/null 2>&1; then
            print_success "Backend is healthy"
            backend_healthy=1
            break
        else
            print_info "Backend not ready yet, retrying in $HEALTH_CHECK_DELAY seconds... ($i/$HEALTH_CHECK_RETRIES)"
            sleep $HEALTH_CHECK_DELAY
        fi
    done
    
    if [ $backend_healthy -eq 0 ]; then
        print_error "Backend health check failed"
        print_info "Check logs with: docker-compose logs ai-service"
        all_healthy=0
    fi
    
    # Check Ollama
    print_info "Checking Ollama (port 11434)..."
    if curl -s -f http://localhost:11434/api/tags >/dev/null 2>&1; then
        print_success "Ollama is healthy"
    else
        print_warning "Ollama not responding yet (may still be starting)"
        all_healthy=0
    fi
    
    if [ $all_healthy -eq 0 ]; then
        print_warning "Some services may still be starting. Wait a few more seconds and check again."
    fi
}

# Pull Ollama model
pull_ollama_model() {
    print_header "Setting Up Ollama Model"
    
    print_info "Checking if model '$OLLAMA_MODEL' is already available..."
    
    # Check if model exists
    if docker exec smart-invoice-ollama ollama list 2>/dev/null | grep -q "$OLLAMA_MODEL"; then
        print_success "Model '$OLLAMA_MODEL' is already available"
        return 0
    fi
    
    print_info "Model '$OLLAMA_MODEL' not found. Pulling model..."
    print_warning "This may take 5-10 minutes (model is ~4.7GB)"
    
    if docker exec -it smart-invoice-ollama ollama pull "$OLLAMA_MODEL"; then
        print_success "Model '$OLLAMA_MODEL' pulled successfully"
    else
        print_error "Failed to pull model"
        print_info "You can pull it manually later with:"
        print_info "  docker exec -it smart-invoice-ollama ollama pull $OLLAMA_MODEL"
        return 1
    fi
}

# Verify setup
verify_setup() {
    print_header "Verifying Setup"
    
    local all_verified=1
    
    # Verify containers are running
    print_info "Checking container status..."
    if docker-compose ps | grep -q "Up"; then
        print_success "Containers are running"
        docker-compose ps
    else
        print_error "Some containers are not running"
        docker-compose ps
        all_verified=0
    fi
    
    # Verify model is available
    print_info "Verifying Ollama model..."
    if docker exec smart-invoice-ollama ollama list 2>/dev/null | grep -q "$OLLAMA_MODEL"; then
        print_success "Ollama model '$OLLAMA_MODEL' is available"
    else
        print_warning "Ollama model '$OLLAMA_MODEL' is not available"
        print_info "Run: docker exec -it smart-invoice-ollama ollama pull $OLLAMA_MODEL"
        all_verified=0
    fi
    
    # Test backend API
    print_info "Testing backend API..."
    if curl -s http://localhost:8000/health | grep -q "healthy"; then
        print_success "Backend API is responding"
    else
        print_warning "Backend API test failed"
        all_verified=0
    fi
    
    # Test frontend
    print_info "Testing frontend..."
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 | grep -q "200"; then
        print_success "Frontend is accessible"
    else
        print_warning "Frontend test failed"
        all_verified=0
    fi
    
    if [ $all_verified -eq 1 ]; then
        print_success "Setup verification complete!"
    else
        print_warning "Some verifications failed. Check the messages above."
    fi
}

# Print next steps
print_next_steps() {
    print_header "Setup Complete!"
    
    echo ""
    echo -e "${GREEN}Your Smart Invoice POC is ready!${NC}"
    echo ""
    echo "Access the application:"
    echo "  • Frontend:  http://localhost:3000"
    echo "  • Backend:   http://localhost:8000"
    echo "  • API Docs:  http://localhost:8000/docs"
    echo ""
    echo "Useful commands:"
    echo "  • View logs:     docker-compose logs -f"
    echo "  • Stop services: docker-compose down"
    echo "  • Restart:       docker-compose restart"
    echo ""
    echo "Documentation:"
    echo "  • Quick Start:  ./GETTING_STARTED.md"
    echo "  • Operations:   ./OPERATIONS.md"
    echo "  • README:        ./README.md"
    echo ""
}

# Main execution
main() {
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  Smart Invoice POC - Setup Script     ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
    echo ""
    
    check_prerequisites
    start_services
    check_service_health
    pull_ollama_model
    verify_setup
    print_next_steps
}

# Run main function
main

