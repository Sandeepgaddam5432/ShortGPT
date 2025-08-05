#!/bin/bash

# Advanced YouTube Video Creator Deployment Script
# This script automates the setup and deployment of the platform

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check Python version
check_python_version() {
    if command_exists python3; then
        python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
        required_version="3.8"
        
        if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
            print_success "Python $python_version is installed"
            return 0
        else
            print_error "Python $python_version is installed, but Python 3.8+ is required"
            return 1
        fi
    else
        print_error "Python 3 is not installed"
        return 1
    fi
}

# Function to check system dependencies
check_system_dependencies() {
    print_status "Checking system dependencies..."
    
    # Check FFmpeg
    if command_exists ffmpeg; then
        print_success "FFmpeg is installed"
    else
        print_error "FFmpeg is not installed"
        print_status "Please install FFmpeg: https://ffmpeg.org/download.html"
        return 1
    fi
    
    # Check ImageMagick
    if command_exists convert; then
        print_success "ImageMagick is installed"
    else
        print_error "ImageMagick is not installed"
        print_status "Please install ImageMagick: https://imagemagick.org/script/download.php"
        return 1
    fi
    
    return 0
}

# Function to install Python dependencies
install_python_dependencies() {
    print_status "Installing Python dependencies..."
    
    if [ -f "requirements.txt" ]; then
        pip3 install -r requirements.txt
        print_success "Python dependencies installed successfully"
    else
        print_error "requirements.txt not found"
        return 1
    fi
}

# Function to setup environment
setup_environment() {
    print_status "Setting up environment..."
    
    # Create necessary directories
    mkdir -p .database .logs/gpt_logs .logs/google_ai_logs temp videos app/static app/templates
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        cat > .env << EOF
# Advanced YouTube Video Creator Environment Variables
GOOGLE_AI_API_KEY=your_api_key_here
LOG_LEVEL=INFO
DB_PASSWORD=video_creator_password
EOF
        print_warning "Created .env file. Please update GOOGLE_AI_API_KEY with your actual API key"
    fi
    
    print_success "Environment setup completed"
}

# Function to check API key
check_api_key() {
    if [ -z "$GOOGLE_AI_API_KEY" ]; then
        print_warning "GOOGLE_AI_API_KEY is not set"
        print_status "Please set your Google AI Studio API key:"
        print_status "export GOOGLE_AI_API_KEY='your_api_key_here'"
        return 1
    else
        print_success "Google AI Studio API key is configured"
        return 0
    fi
}

# Function to run health checks
run_health_checks() {
    print_status "Running health checks..."
    
    # Check if the application starts
    timeout 30s python3 -c "
import sys
sys.path.append('.')
try:
    from shortGPT.config.google_ai_config import google_ai_config
    print('✅ Configuration loaded successfully')
except Exception as e:
    print(f'❌ Configuration error: {e}')
    sys.exit(1)
" || {
        print_error "Health check failed"
        return 1
    }
    
    print_success "Health checks passed"
    return 0
}

# Function to start the application
start_application() {
    print_status "Starting Advanced YouTube Video Creator..."
    
    if [ "$1" = "docker" ]; then
        # Start with Docker
        if command_exists docker && command_exists docker-compose; then
            print_status "Starting with Docker Compose..."
            docker-compose up -d
            print_success "Application started with Docker"
            print_status "Access the web interface at: http://localhost:8000"
        else
            print_error "Docker or Docker Compose is not installed"
            return 1
        fi
    else
        # Start directly with Python
        print_status "Starting with Python..."
        python3 runAdvancedVideoCreator.py
    fi
}

# Function to show usage
show_usage() {
    echo "Advanced YouTube Video Creator Deployment Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --check-only     Only run system checks without starting"
    echo "  --docker         Start the application using Docker"
    echo "  --legacy         Start the legacy ShortGPT interface"
    echo "  --help           Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                    # Start with Python"
    echo "  $0 --docker           # Start with Docker"
    echo "  $0 --check-only       # Only run checks"
    echo "  $0 --legacy           # Start legacy interface"
}

# Main function
main() {
    echo "🎬 Advanced YouTube Video Creator"
    echo "=================================="
    echo ""
    
    # Parse command line arguments
    CHECK_ONLY=false
    USE_DOCKER=false
    USE_LEGACY=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --check-only)
                CHECK_ONLY=true
                shift
                ;;
            --docker)
                USE_DOCKER=true
                shift
                ;;
            --legacy)
                USE_LEGACY=true
                shift
                ;;
            --help)
                show_usage
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
        esac
    done
    
    # Run checks
    print_status "Running system checks..."
    
    if ! check_python_version; then
        exit 1
    fi
    
    if ! check_system_dependencies; then
        exit 1
    fi
    
    if ! install_python_dependencies; then
        exit 1
    fi
    
    setup_environment
    
    if ! check_api_key; then
        print_warning "Continuing without API key. Some features may not work."
    fi
    
    if ! run_health_checks; then
        exit 1
    fi
    
    print_success "All checks completed successfully!"
    
    if [ "$CHECK_ONLY" = true ]; then
        print_status "Check-only mode. Exiting."
        exit 0
    fi
    
    # Start the application
    if [ "$USE_LEGACY" = true ]; then
        print_status "Starting legacy ShortGPT interface..."
        python3 runShortGPT.py
    else
        start_application $([ "$USE_DOCKER" = true ] && echo "docker")
    fi
}

# Run main function with all arguments
main "$@"