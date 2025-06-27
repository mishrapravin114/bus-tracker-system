#!/bin/bash

# Bus Tracker Setup Script
# This script sets up the complete Bus Tracker application

set -e

echo "🚌 Bus Tracker Setup Script"
echo "=========================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.8+"
        exit 1
    fi
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js 16+"
        exit 1
    fi
    
    # Check npm
    if ! command -v npm &> /dev/null; then
        print_error "npm is not installed. Please install npm"
        exit 1
    fi
    
    # Check PostgreSQL
    if ! command -v psql &> /dev/null; then
        print_warning "PostgreSQL is not installed. Please install PostgreSQL"
        print_warning "You can install it from: https://www.postgresql.org/download/"
    fi
    
    print_status "System requirements check completed"
}

# Setup backend
setup_backend() {
    print_status "Setting up backend..."
    
    cd backend
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    print_status "Activating virtual environment..."
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        print_status "Creating .env file..."
        cp env.example .env
        print_warning "Please update the .env file with your configuration"
    fi
    
    cd ..
    print_status "Backend setup completed"
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend
    
    # Install dependencies
    print_status "Installing Node.js dependencies..."
    npm install
    
    cd ..
    print_status "Frontend setup completed"
}

# Setup database
setup_database() {
    print_status "Setting up database..."
    
    # Check if PostgreSQL is running
    if ! pg_isready &> /dev/null; then
        print_warning "PostgreSQL is not running. Please start PostgreSQL service"
        print_warning "On Ubuntu/Debian: sudo systemctl start postgresql"
        print_warning "On macOS: brew services start postgresql"
        return
    fi
    
    # Create database
    print_status "Creating database..."
    createdb bus_tracker 2>/dev/null || print_warning "Database 'bus_tracker' already exists or could not be created"
    
    # Run schema
    print_status "Running database schema..."
    psql -d bus_tracker -f database/schema.sql
    
    print_status "Database setup completed"
}

# Create start scripts
create_start_scripts() {
    print_status "Creating start scripts..."
    
    # Backend start script
    cat > start_backend.sh << 'EOF'
#!/bin/bash
cd backend
source venv/bin/activate
python main.py
EOF
    
    # Frontend start script
    cat > start_frontend.sh << 'EOF'
#!/bin/bash
cd frontend
npm start
EOF
    
    # Make scripts executable
    chmod +x start_backend.sh start_frontend.sh
    
    print_status "Start scripts created"
}

# Main setup function
main() {
    check_requirements
    setup_backend
    setup_frontend
    setup_database
    create_start_scripts
    
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Update backend/.env with your configuration"
    echo "2. Start the backend: ./start_backend.sh"
    echo "3. Start the frontend: ./start_frontend.sh"
    echo "4. Open http://localhost:3000 in your browser"
    echo ""
    echo "Default login credentials:"
    echo "Phone: +919876543210"
    echo "Password: password123"
    echo ""
    echo "For more information, see README.md"
}

# Run main function
main "$@" 