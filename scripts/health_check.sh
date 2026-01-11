#!/bin/bash
# Health Check Monitoring Script for AadhaarSecureSign
# Usage: ./health_check.sh [--continuous]

set -e

BASE_URL="${BASE_URL:-http://localhost}"
SERVICES=("gateway:80" "identity-service:/api/identity/verify-uid" "org-service:/api/org/orgs" "signing-service:/api/sign/health")

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

check_service() {
    local name=$1
    local endpoint=$2
    local start_time=$(date +%s%N)
    
    if curl -sf -o /dev/null -w "%{http_code}" "${BASE_URL}${endpoint}" > /dev/null 2>&1; then
        local end_time=$(date +%s%N)
        local latency=$(( (end_time - start_time) / 1000000 ))
        echo -e "${GREEN}✓${NC} ${name}: UP (${latency}ms)"
        return 0
    else
        echo -e "${RED}✗${NC} ${name}: DOWN"
        return 1
    fi
}

print_header() {
    echo ""
    echo "=============================================="
    echo "🏥 AadhaarSecureSign Health Check"
    echo "   $(date '+%Y-%m-%d %H:%M:%S')"
    echo "=============================================="
    echo ""
}

run_checks() {
    local failed=0
    
    print_header
    
    # Check Docker containers
    echo "📦 Docker Containers:"
    docker compose ps --format "table {{.Name}}\t{{.Status}}" 2>/dev/null || echo "⚠️  Docker Compose not available"
    echo ""
    
    # Check HTTP endpoints
    echo "🌐 Service Endpoints:"
    
    # Gateway
    check_service "Gateway" "/" || ((failed++))
    
    # Identity Service (use POST with data)
    local identity_response=$(curl -sf -X POST "${BASE_URL}/api/identity/verify-geo" \
        -H "Content-Type: application/json" \
        -d '{"pincode":"110001","state":"Delhi","district":"New Delhi"}' 2>/dev/null)
    if [ -n "$identity_response" ]; then
        echo -e "${GREEN}✓${NC} Identity Service: UP"
    else
        echo -e "${RED}✗${NC} Identity Service: DOWN"
        ((failed++))
    fi
    
    # Org Service  
    check_service "Org Service" "/api/org/orgs" || ((failed++))
    
    # Signing Service
    check_service "Signing Service" "/api/sign/health" || ((failed++))
    
    # C Crypto Check
    echo ""
    echo "🔐 C Crypto Library:"
    response=$(curl -sf "${BASE_URL}/api/sign/health" 2>/dev/null || echo '{}')
    if echo "$response" | grep -q '"c_crypto":true'; then
        echo -e "${GREEN}✓${NC} libaadhaar_crypto.so: ACTIVE"
    else
        echo -e "${YELLOW}⚠${NC} libaadhaar_crypto.so: Using Python fallback"
    fi
    
    echo ""
    echo "=============================================="
    if [ $failed -eq 0 ]; then
        echo -e "${GREEN}All services healthy!${NC}"
    else
        echo -e "${RED}${failed} service(s) unhealthy${NC}"
    fi
    echo "=============================================="
    echo ""
    
    return $failed
}

# Main execution
if [ "$1" == "--continuous" ]; then
    echo "Running continuous health checks (Ctrl+C to stop)..."
    while true; do
        run_checks
        sleep 30
    done
else
    run_checks
fi
