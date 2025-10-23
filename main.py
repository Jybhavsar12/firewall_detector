#!/usr/bin/env python3
"""
Firewall Detector Pro - Advanced Network Security Scanner
"""

import argparse
import sys
import os
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

def main():
    parser = argparse.ArgumentParser(description="🔥 Firewall Detector Pro")
    parser.add_argument('--mode', choices=['scan', 'web', 'stealth'], 
                       default='web', help='Operation mode')
    parser.add_argument('--target', help='Target IP or domain')
    parser.add_argument('--ports', default='1-1000', help='Port range')
    parser.add_argument('--host', default='0.0.0.0', help='Web server host')
    parser.add_argument('--port', type=int, default=5004, help='Web server port')
    parser.add_argument('--stealth', action='store_true', help='Enable stealth mode')
    
    args = parser.parse_args()
    
    print("🔥 Firewall Detector Pro")
    print("=" * 40)
    
    if args.mode == 'web':
        print(f"🌐 Starting web interface on {args.host}:{args.port}")
        try:
            from web.app import app, socketio
            socketio.run(app, host=args.host, port=args.port, debug=False)
        except ImportError as e:
            print(f"❌ Web interface error: {e}")
            print("💡 Install dependencies: pip install flask flask-socketio")
            sys.exit(1)
    
    elif args.mode == 'scan':
        if not args.target:
            print("❌ Please specify target with --target")
            sys.exit(1)
        
        print(f"🔍 Scanning {args.target}...")
        from core.scanner import PortScanner
        scanner = PortScanner(args.target)
        start, end = map(int, args.ports.split('-'))
        open_ports = scanner.scan_range(start, end)
        print(f"✅ Open ports: {open_ports}")
        
    elif args.mode == 'stealth':
        if not args.target:
            print("❌ Please specify target with --target")
            sys.exit(1)
        
        print(f"🥷 Stealth scanning {args.target}...")
        # Stealth scanning implementation

if __name__ == "__main__":
    main()
