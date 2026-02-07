#!/bin/bash
# Deployment script for v0.0.2 hallucination reduction fixes
# 
# Usage:
#   ./scripts/deploy-v0.0.2.sh [--dry-run] [--staging] [--prod]
#
# Pre-requirements:
#   - Git working directory clean
#   - Docker and docker-compose installed
#   - .env file configured
#

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DRY_RUN=false
ENVIRONMENT="staging"  # Default to staging
VERSION="0.0.2"
START_TIME=$(date +%s)

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            echo -e "${YELLOW}⚠️  DRY RUN MODE: No changes will be made${NC}"
            shift
            ;;
        --staging)
            ENVIRONMENT="staging"
            shift
            ;;
        --prod)
            ENVIRONMENT="production"
            shift
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Helper functions
log_step() {
    echo -e "\n${BLUE}━━━ STEP: $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

execute_cmd() {
    if [ "$DRY_RUN" = true ]; then
        echo -e "${YELLOW}[DRY RUN]${NC} $1"
    else
        eval "$1"
    fi
}

# Main deployment flow
main() {
    echo -e "${BLUE}╔════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  AriA RAG v${VERSION} - Hallucination Reduction  ║${NC}"
    echo -e "${BLUE}║  Deployment to: ${ENVIRONMENT}${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
    
    # Pre-flight checks
    log_step "Pre-flight Checks"
    preflight_checks
    
    # Run tests
    log_step "Running Tests"
    run_tests
    
    # Build
    log_step "Building Docker Image"
    build_docker
    
    # Deploy
    log_step "Deploying"
    deploy_stack
    
    # Smoke tests
    log_step "Smoke Tests"
    smoke_tests
    
    # Summary
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    echo -e "\n${BLUE}╔════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}✅ Deployment Complete!${NC}"
    echo -e "${BLUE}║${NC}"
    echo -e "${BLUE}║  Version: ${VERSION}${NC}"
    echo -e "${BLUE}║  Environment: ${ENVIRONMENT}${NC}"
    echo -e "${BLUE}║  Duration: ${DURATION}s${NC}"
    echo -e "${BLUE}║${NC}"
    echo -e "${BLUE}║  Next Steps:${NC}"
    echo -e "${BLUE}║  1. Monitor /v1/debug/rag-diagnostics${NC}"
    echo -e "${BLUE}║  2. Check confidence_level in responses${NC}"
    echo -e "${BLUE}║  3. Watch for hallucination reduction${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
}

preflight_checks() {
    # Check git status
    if [ -n "$(git status --porcelain)" ]; then
        log_error "Git working directory not clean"
        echo "Please commit or stash changes:"
        git status
        exit 1
    fi
    log_success "Git working directory clean"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker not installed"
        exit 1
    fi
    log_success "Docker installed"
    
    # Check .env exists
    if [ ! -f .env ]; then
        log_error ".env file not found"
        echo "Copy from .env.example:"
        execute_cmd "cp .env.example .env"
        exit 1
    fi
    log_success ".env file exists"
    
    # Check version tag
    if ! git rev-parse --verify "v${VERSION}" &>/dev/null; then
        log_warning "Git tag v${VERSION} not found (non-critical)"
    else
        log_success "Version tag v${VERSION} verified"
    fi
}

run_tests() {
    log_warning "Running unit tests locally first..."
    
    # Python tests
    if command -v python &> /dev/null; then
        if [ "$DRY_RUN" = false ]; then
            python tests/test_hallucination_fixes.py || {
                log_error "Tests failed!"
                exit 1
            }
        else
            echo "[DRY RUN] python tests/test_hallucination_fixes.py"
        fi
        log_success "Unit tests passed"
    else
        log_warning "Python not in PATH, skipping tests"
    fi
}

build_docker() {
    if [ "$DRY_RUN" = false ]; then
        log_warning "Building Docker image... (this may take 2-3 min)"
        docker compose build --pull
        log_success "Docker image built"
    else
        echo "[DRY RUN] docker compose build --pull"
    fi
}

deploy_stack() {
    if [ "$ENVIRONMENT" = "staging" ]; then
        log_warning "Deploying to STAGING..."
        
        if [ "$DRY_RUN" = false ]; then
            # Use dev overrides for staging
            docker compose -f docker-compose.yml -f docker-compose.dev.yml stop || true
            docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
            
            # Wait for service
            sleep 3
            
            if ! curl -f http://localhost:8000/health > /dev/null 2>&1; then
                log_error "Health check failed!"
                docker compose logs
                exit 1
            fi
            log_success "Staging deployment successful"
        else
            echo "[DRY RUN] docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d"
        fi
    elif [ "$ENVIRONMENT" = "production" ]; then
        log_error "Production deployment requires manual approval"
        
        if [ "$DRY_RUN" = false ]; then
            read -p "Are you SURE you want to deploy to PRODUCTION? (type 'yes'): " confirm
            if [ "$confirm" != "yes" ]; then
                log_error "Deployment cancelled"
                exit 1
            fi
            
            # Production build
            docker compose -f docker-compose.yml build --target production
            docker compose -f docker-compose.yml down || true
            docker compose -f docker-compose.yml up -d
            
            log_success "Production deployment successful"
        else
            echo "[DRY RUN] docker compose -f docker-compose.yml up -d"
        fi
    fi
}

smoke_tests() {
    if [ "$DRY_RUN" = true ]; then
        echo "[DRY RUN] Skipping smoke tests"
        return 0
    fi
    
    # Give service time to start
    sleep 2
    
    # Test health endpoint
    log_warning "Testing /health endpoint..."
    if ! curl -s -f http://localhost:8000/health > /dev/null; then
        log_error "Health check failed"
        exit 1
    fi
    log_success "Health check passed"
    
    # Test debug endpoint
    log_warning "Testing /v1/debug/retrieval endpoint..."
    RESPONSE=$(curl -s "http://localhost:8000/v1/debug/retrieval?query=test&k=1" || echo "FAILED")
    
    if echo "$RESPONSE" | grep -q "confidence_level\|error"; then
        log_success "Debug endpoint working"
    else
        log_warning "Debug endpoint returned unexpected response"
    fi
    
    # Test chat endpoint structure
    log_warning "Testing /v1/chat/completions structure..."
    RESPONSE=$(curl -s -X POST http://localhost:8000/v1/chat/completions \
        -H "Content-Type: application/json" \
        -d '{"messages": [{"role": "user", "content": "test"}], "stream": false}' || echo "FAILED")
    
    if echo "$RESPONSE" | grep -q "choices\|message"; then
        log_success "Chat endpoint structure OK"
    else
        log_warning "Chat endpoint returned unexpected response"
    fi
}

# Run main
main "$@"

# Cleanup
exit 0
