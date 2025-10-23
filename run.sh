#!/bin/bash

echo "🔥 Firewall Detector Pro - Setup & Launch"
echo "========================================"

# Check Python version
python3 --version || {
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
}

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

# Create necessary directories
mkdir -p {core,utils,web/templates,web/static,reports,logs}

# Set permissions for raw sockets (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🔧 Setting network capabilities..."
    sudo setcap cap_net_raw,cap_net_admin=eip $(which python3) 2>/dev/null || {
        echo "⚠️  Warning: Could not set network capabilities"
        echo "   Some features may require sudo privileges"
    }
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Launch Options:"
echo "  Web Interface:    python3 main.py --mode web"
echo "  Command Line:     python3 main.py --mode scan --target 192.168.1.1"
echo "  Stealth Mode:     python3 main.py --mode stealth --target example.com"
echo ""
echo "🌐 Web Dashboard: http://localhost:5004"
echo ""

# Auto-start web interface
read -p "Start web interface now? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🌐 Starting web interface..."
    python3 main.py --mode web
fi