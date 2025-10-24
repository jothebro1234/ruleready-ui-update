#!/bin/bash

echo "🚀 Starting RuleReady Full Application with Real Web Scraper..."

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

# Check if Python virtual environment exists
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install Python dependencies
print_status "Installing Python dependencies..."
source venv/bin/activate
pip install -r requirements.txt > /dev/null 2>&1

# Install Node.js dependencies for the main app
print_status "Installing Node.js dependencies..."
cd ruleready
npm install > /dev/null 2>&1

# Go back to root directory
cd ..

print_success "Dependencies installed successfully!"

# Function to cleanup background processes
cleanup() {
    print_warning "Shutting down servers..."
    if [ ! -z "$FLASK_PID" ]; then
        kill $FLASK_PID 2>/dev/null
    fi
    if [ ! -z "$REACT_PID" ]; then
        kill $REACT_PID 2>/dev/null
    fi
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start Flask API server in background
print_status "Starting Flask API server on port 5001..."
source venv/bin/activate
python3 flask_api.py &
FLASK_PID=$!

# Wait for Flask to start
sleep 3

# Check if Flask is running
if curl -s http://localhost:5001/api/health > /dev/null; then
    print_success "Flask API server is running at http://localhost:5001"
else
    print_error "Failed to start Flask API server"
    exit 1
fi

# Start React development server in background
print_status "Starting React development server on port 5173..."
cd ruleready
npm run dev &
REACT_PID=$!

# Wait for React to start
sleep 5

# Check if React is running
if curl -s http://localhost:5173 > /dev/null; then
    print_success "React development server is running at http://localhost:5173"
else
    print_error "Failed to start React development server"
    cleanup
    exit 1
fi

echo ""
echo "🎉 RuleReady Application is now running!"
echo ""
echo "📱 Frontend (React): http://localhost:5173"
echo "🔧 Backend API (Flask): http://localhost:5001"
echo ""
echo "🌐 Web Scraper Features:"
echo "   • Real-time web scraping"
echo "   • PDF detection and download"
echo "   • Text extraction and analysis"
echo "   • Link discovery"
echo "   • Scraping history"
echo ""
echo "📝 How to use:"
echo "   1. Go to http://localhost:5173"
echo "   2. Sign up or sign in"
echo "   3. Select 'Web Scraper' in preferences"
echo "   4. Use the Web Scraper tab in the dashboard"
echo "   5. Enter any URL and click 'Scrape'"
echo ""
echo "🛑 Press Ctrl+C to stop both servers"
echo ""

# Wait for user to stop
wait