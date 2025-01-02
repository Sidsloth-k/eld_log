#!/bin/bash

# ELD Logs Frontend Startup Script

echo "Starting ELD Logs Frontend..."
echo "================================"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed. Please install Node.js v14 or higher."
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "ERROR: npm is not installed. Please install npm."
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 14 ]; then
    echo "WARNING: Node.js version $NODE_VERSION detected. Recommended version is 14 or higher."
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.example .env
    echo "Please edit .env file to configure your API URL."
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Check if backend is running
echo "Checking backend connection..."
if curl -s http://localhost:8000/api/health/ > /dev/null; then
    echo "✓ Backend is running"
else
    echo "⚠ WARNING: Backend is not running on port 8000"
    echo "Please start the backend server before using the frontend."
fi

echo ""
echo "Starting React development server..."
echo "Frontend will be available at: http://localhost:3000"
echo "Press Ctrl+C to stop the server"
echo ""

# Start the React development server
npm start
