#!/bin/bash

# Smart Invoice POC - Docker Cleanup and Restart Script
# This script helps clean up and restart Docker services

set -e

echo "=========================================="
echo "Smart Invoice POC - Docker Cleanup"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check if Docker is running
check_docker() {
    echo "Checking Docker daemon..."
    if docker info > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Docker is running${NC}"
        return 0
    else
        echo -e "${RED}✗ Docker is not running${NC}"
        return 1
    fi
}

# Start Docker (macOS)
start_docker_macos() {
    echo "Attempting to start Docker Desktop..."
    open -a Docker
    echo "Waiting for Docker to start (this may take 30-60 seconds)..."
    
    for i in {1..30}; do
        if docker info > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Docker started successfully${NC}"
            return 0
        fi
        echo -n "."
        sleep 2
    done
    
    echo -e "\n${RED}✗ Docker did not start in time${NC}"
    echo "Please start Docker Desktop manually and try again"
    return 1
}

# Stop all containers
stop_containers() {
    echo ""
    echo "Stopping all containers..."
    docker-compose down 2>/dev/null || true
    echo -e "${GREEN}✓ Containers stopped${NC}"
}

# Remove containers
remove_containers() {
    echo ""
    echo "Removing containers..."
    docker-compose rm -f 2>/dev/null || true
    echo -e "${GREEN}✓ Containers removed${NC}"
}

# Remove volumes (optional - use with caution)
remove_volumes() {
    if [ "$1" == "--remove-volumes" ]; then
        echo ""
        echo -e "${YELLOW}⚠ Removing volumes (this will delete Ollama model data)${NC}"
        read -p "Are you sure? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            docker-compose down -v 2>/dev/null || true
            echo -e "${GREEN}✓ Volumes removed${NC}"
        else
            echo "Skipping volume removal"
        fi
    fi
}

# Clean up Docker system (optional)
cleanup_docker() {
    if [ "$1" == "--deep-clean" ]; then
        echo ""
        echo -e "${YELLOW}⚠ Performing deep Docker cleanup${NC}"
        read -p "This will remove unused containers, networks, images. Continue? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            docker system prune -f
            echo -e "${GREEN}✓ Docker system cleaned${NC}"
        else
            echo "Skipping deep cleanup"
        fi
    fi
}

# Rebuild images
rebuild_images() {
    echo ""
    echo "Rebuilding Docker images..."
    docker-compose build --no-cache
    echo -e "${GREEN}✓ Images rebuilt${NC}"
}

# Start services
start_services() {
    echo ""
    echo "Starting services..."
    docker-compose up -d
    echo -e "${GREEN}✓ Services started${NC}"
}

# Show status
show_status() {
    echo ""
    echo "=========================================="
    echo "Service Status"
    echo "=========================================="
    docker-compose ps
    echo ""
    echo "To view logs: docker-compose logs -f"
    echo "To stop: docker-compose down"
}

# Main execution
main() {
    # Check Docker
    if ! check_docker; then
        # Try to start Docker (macOS)
        if [[ "$OSTYPE" == "darwin"* ]]; then
            start_docker_macos
            if ! check_docker; then
                echo ""
                echo -e "${RED}Error: Could not start Docker${NC}"
                echo "Please start Docker Desktop manually:"
                echo "  1. Open Docker Desktop application"
                echo "  2. Wait for it to fully start"
                echo "  3. Run this script again"
                exit 1
            fi
        else
            echo ""
            echo -e "${RED}Error: Docker is not running${NC}"
            echo "Please start Docker manually and try again"
            exit 1
        fi
    fi
    
    # Parse arguments
    REMOVE_VOLUMES=false
    DEEP_CLEAN=false
    REBUILD=false
    
    for arg in "$@"; do
        case $arg in
            --remove-volumes)
                REMOVE_VOLUMES=true
                ;;
            --deep-clean)
                DEEP_CLEAN=true
                ;;
            --rebuild)
                REBUILD=true
                ;;
        esac
    done
    
    # Stop and remove containers
    stop_containers
    remove_containers
    
    # Optional: Remove volumes
    if [ "$REMOVE_VOLUMES" == true ]; then
        remove_volumes --remove-volumes
    fi
    
    # Optional: Deep clean
    if [ "$DEEP_CLEAN" == true ]; then
        cleanup_docker --deep-clean
    fi
    
    # Rebuild if requested
    if [ "$REBUILD" == true ]; then
        rebuild_images
    fi
    
    # Start services
    start_services
    
    # Show status
    show_status
    
    echo ""
    echo "=========================================="
    echo -e "${GREEN}Setup Complete!${NC}"
    echo "=========================================="
    echo ""
    echo "Next steps:"
    echo "1. Wait 30 seconds for Ollama to start"
    echo "2. Pull the model: docker exec -it smart-invoice-ollama ollama pull llama3"
    echo "3. Access frontend: http://localhost:3000"
    echo "4. Access backend: http://localhost:8000"
    echo ""
}

# Run main function
main "$@"

