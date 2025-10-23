#!/usr/bin/env python3
"""Port scanning functionality"""

import socket
from concurrent.futures import ThreadPoolExecutor

class PortScanner:
    def __init__(self, target, timeout=3):
        self.target = target
        self.timeout = timeout
    
    def scan_port(self, port):
        """Scan single port"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            result = sock.connect_ex((self.target, port))
            sock.close()
            return port if result == 0 else None
        except:
            return None
    
    def scan_range(self, start_port, end_port):
        """Scan port range"""
        open_ports = []
        with ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(self.scan_port, port) 
                      for port in range(start_port, end_port + 1)]
            for future in futures:
                result = future.result()
                if result:
                    open_ports.append(result)
        return open_ports
