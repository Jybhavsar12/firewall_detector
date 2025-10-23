from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import threading
import asyncio
import json
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.firewall_scanner import FirewallScanner
from core.port_analyzer import PortAnalyzer
from core.stealth_scanner import StealthScanner
from utils.report_generator import ReportGenerator

app = Flask(__name__)
app.config['SECRET_KEY'] = 'firewall_detector_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables for scan state
scan_results = {}
scan_progress = {'current': 0, 'total': 0, 'status': 'idle'}
active_scans = {}

@app.route('/')
def dashboard():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/scanner')
def scanner_page():
    """Scanner interface"""
    return render_template('scanner.html')

@app.route('/results')
def results_page():
    """Results and reports"""
    return render_template('results.html')

@app.route('/stealth')
def stealth_page():
    """Stealth scanning interface"""
    return render_template('stealth.html')

# API Routes
@app.route('/api/scan/start', methods=['POST'])
def start_scan():
    """Start firewall detection scan"""
    data = request.json
    target = data.get('target')
    ports = data.get('ports', '1-1000')
    stealth = data.get('stealth', False)
    
    if not target:
        return jsonify({'error': 'Target is required'}), 400
    
    # Start scan in background thread
    scan_id = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    thread = threading.Thread(target=run_scan_async, args=(scan_id, target, ports, stealth))
    thread.daemon = True
    thread.start()
    
    return jsonify({'scan_id': scan_id, 'status': 'started'})

@app.route('/api/scan/status/<scan_id>')
def get_scan_status(scan_id):
    """Get scan status"""
    if scan_id in active_scans:
        return jsonify(active_scans[scan_id])
    return jsonify({'status': 'not_found'}), 404

@app.route('/api/results/<scan_id>')
def get_scan_results(scan_id):
    """Get scan results"""
    if scan_id in scan_results:
        return jsonify(scan_results[scan_id])
    return jsonify({'error': 'Results not found'}), 404

@app.route('/api/export/<scan_id>')
def export_results(scan_id):
    """Export scan results"""
    if scan_id not in scan_results:
        return jsonify({'error': 'Results not found'}), 404
    
    format_type = request.args.get('format', 'json')
    
    try:
        report_gen = ReportGenerator()
        filename = f"firewall_scan_{scan_id}.{format_type}"
        report_gen.generate_report(scan_results[scan_id], filename)
        
        return jsonify({'filename': filename, 'status': 'exported'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Socket.IO Events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    emit('status', {'message': 'Connected to Firewall Detector'})

@socketio.on('start_realtime_scan')
def handle_realtime_scan(data):
    """Handle real-time scanning request"""
    target = data.get('target')
    if not target:
        emit('scan_error', {'error': 'Target is required'})
        return
    
    # Start real-time scan
    scan_id = f"realtime_{datetime.now().strftime('%H%M%S')}"
    thread = threading.Thread(target=realtime_scan, args=(scan_id, target))
    thread.daemon = True
    thread.start()

def run_scan_async(scan_id, target, ports, stealth):
    """Run scan asynchronously"""
    try:
        # Initialize scan status
        active_scans[scan_id] = {
            'status': 'initializing',
            'progress': 0,
            'target': target,
            'start_time': datetime.now().isoformat()
        }
        
        # Create event loop for async operations
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Initialize scanners
        scanner = FirewallScanner(target)
        port_analyzer = PortAnalyzer(target)
        stealth_scanner = StealthScanner(target) if stealth else None
        
        results = {'target': target, 'scan_id': scan_id}
        
        # Update progress
        active_scans[scan_id]['status'] = 'detecting_firewall'
        active_scans[scan_id]['progress'] = 20
        socketio.emit('scan_progress', active_scans[scan_id])
        
        # Firewall detection
        results['firewall_detected'] = loop.run_until_complete(scanner.detect_firewall())
        
        # Update progress
        active_scans[scan_id]['status'] = 'scanning_ports'
        active_scans[scan_id]['progress'] = 50
        socketio.emit('scan_progress', active_scans[scan_id])
        
        # Port scanning
        results['port_scan'] = loop.run_until_complete(port_analyzer.scan_ports(ports))
        
        # Stealth scanning if enabled
        if stealth_scanner:
            active_scans[scan_id]['status'] = 'stealth_scanning'
            active_scans[scan_id]['progress'] = 75
            socketio.emit('scan_progress', active_scans[scan_id])
            
            results['stealth_scan'] = loop.run_until_complete(stealth_scanner.stealth_scan(ports))
        
        # Fingerprinting
        active_scans[scan_id]['status'] = 'fingerprinting'
        active_scans[scan_id]['progress'] = 90
        socketio.emit('scan_progress', active_scans[scan_id])
        
        results['fingerprint'] = loop.run_until_complete(scanner.fingerprint_firewall())
        
        # Complete scan
        active_scans[scan_id]['status'] = 'completed'
        active_scans[scan_id]['progress'] = 100
        active_scans[scan_id]['end_time'] = datetime.now().isoformat()
        
        # Store results
        scan_results[scan_id] = results
        
        # Emit completion
        socketio.emit('scan_complete', {
            'scan_id': scan_id,
            'results': results
        })
        
        loop.close()
        
    except Exception as e:
        active_scans[scan_id]['status'] = 'error'
        active_scans[scan_id]['error'] = str(e)
        socketio.emit('scan_error', {
            'scan_id': scan_id,
            'error': str(e)
        })

def realtime_scan(scan_id, target):
    """Perform real-time scanning with live updates"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        scanner = FirewallScanner(target, timeout=1)
        
        # Quick port check
        common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995]
        
        for i, port in enumerate(common_ports):
            try:
                # Quick TCP connect test
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex((target, port))
                sock.close()
                
                status = 'open' if result == 0 else 'closed'
                
                socketio.emit('realtime_result', {
                    'port': port,
                    'status': status,
                    'progress': int((i + 1) / len(common_ports) * 100)
                })
                
            except Exception as e:
                socketio.emit('realtime_result', {
                    'port': port,
                    'status': 'error',
                    'error': str(e)
                })
        
        loop.close()
        
    except Exception as e:
        socketio.emit('realtime_error', {'error': str(e)})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5004, debug=True)