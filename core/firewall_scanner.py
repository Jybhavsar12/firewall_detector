import socket
import asyncio
import struct
import random
from scapy.all import *
from scapy.layers.inet import IP, TCP, UDP, ICMP

class FirewallScanner:
    def __init__(self, target, timeout=3):
        self.target = target
        self.timeout = timeout
        self.firewall_signatures = {
            'iptables': ['netfilter', 'iptables'],
            'pf': ['pf:', 'OpenBSD'],
            'windows_firewall': ['Windows Filtering Platform'],
            'cisco_asa': ['Cisco ASA', 'FWSM'],
            'checkpoint': ['Check Point', 'FireWall-1'],
            'fortinet': ['FortiGate', 'Fortinet']
        }
    
    async def detect_firewall(self):
        """Comprehensive firewall detection"""
        print("[+] Detecting firewall presence...")
        
        detection_results = {
            'tcp_rst_detection': await self._tcp_rst_detection(),
            'icmp_filtering': await self._icmp_filtering_test(),
            'port_filtering': await self._port_filtering_test(),
            'ttl_analysis': await self._ttl_analysis(),
            'timing_analysis': await self._timing_analysis()
        }
        
        firewall_detected = any(detection_results.values())
        
        if firewall_detected:
            print("🔥 Firewall detected!")
        else:
            print("✅ No firewall detected")
            
        return {
            'detected': firewall_detected,
            'methods': detection_results
        }
    
    async def _tcp_rst_detection(self):
        """Detect firewall by analyzing TCP RST responses"""
        try:
            # Send SYN to closed port
            response = sr1(IP(dst=self.target)/TCP(dport=12345, flags="S"), 
                          timeout=self.timeout, verbose=0)
            
            if response and response.haslayer(TCP):
                if response[TCP].flags == 4:  # RST flag
                    # Analyze RST characteristics
                    if response[TCP].window == 0:
                        return True  # Likely firewall RST
            return False
        except Exception:
            return False
    
    async def _icmp_filtering_test(self):
        """Test ICMP filtering patterns"""
        try:
            # Test different ICMP types
            icmp_types = [0, 3, 8, 11]  # Echo Reply, Dest Unreachable, Echo Request, Time Exceeded
            responses = []
            
            for icmp_type in icmp_types:
                response = sr1(IP(dst=self.target)/ICMP(type=icmp_type), 
                              timeout=self.timeout, verbose=0)
                responses.append(response is not None)
            
            # Selective ICMP filtering indicates firewall
            return not all(responses) and any(responses)
        except Exception:
            return False
    
    async def _port_filtering_test(self):
        """Test for port-based filtering"""
        try:
            common_ports = [22, 23, 53, 80, 135, 139, 443, 445]
            filtered_count = 0
            
            for port in common_ports:
                response = sr1(IP(dst=self.target)/TCP(dport=port, flags="S"), 
                              timeout=self.timeout, verbose=0)
                if not response:
                    filtered_count += 1
            
            # High filtering rate suggests firewall
            return filtered_count > len(common_ports) * 0.5
        except Exception:
            return False
    
    async def _ttl_analysis(self):
        """Analyze TTL values for firewall detection"""
        try:
            ttl_values = []
            
            for _ in range(5):
                response = sr1(IP(dst=self.target)/ICMP(), 
                              timeout=self.timeout, verbose=0)
                if response:
                    ttl_values.append(response.ttl)
            
            if ttl_values:
                # Inconsistent TTL values may indicate firewall
                return len(set(ttl_values)) > 1
            return False
        except Exception:
            return False
    
    async def _timing_analysis(self):
        """Analyze response timing patterns"""
        try:
            import time
            
            timings = []
            for _ in range(10):
                start_time = time.time()
                response = sr1(IP(dst=self.target)/TCP(dport=80, flags="S"), 
                              timeout=self.timeout, verbose=0)
                end_time = time.time()
                
                if response:
                    timings.append(end_time - start_time)
            
            if len(timings) > 5:
                # High variance in timing may indicate rate limiting
                import statistics
                return statistics.stdev(timings) > 0.1
            return False
        except Exception:
            return False
    
    async def fingerprint_firewall(self):
        """Attempt to fingerprint the firewall type"""
        print("[+] Fingerprinting firewall...")
        
        fingerprint_results = {
            'banner_grab': await self._banner_fingerprint(),
            'tcp_options': await self._tcp_options_fingerprint(),
            'fragmentation': await self._fragmentation_test()
        }
        
        return fingerprint_results
    
    async def _banner_fingerprint(self):
        """Try to grab banners that might reveal firewall"""
        try:
            # Try HTTP banner grab
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            
            if sock.connect_ex((self.target, 80)) == 0:
                sock.send(b"GET / HTTP/1.1\r\nHost: " + self.target.encode() + b"\r\n\r\n")
                banner = sock.recv(1024).decode('utf-8', errors='ignore')
                sock.close()
                
                # Check for firewall signatures in banner
                for fw_type, signatures in self.firewall_signatures.items():
                    for sig in signatures:
                        if sig.lower() in banner.lower():
                            return {'type': fw_type, 'banner': banner[:200]}
            
            return None
        except Exception:
            return None
    
    async def _tcp_options_fingerprint(self):
        """Analyze TCP options for firewall fingerprinting"""
        try:
            # Send TCP packet with specific options
            response = sr1(IP(dst=self.target)/TCP(dport=80, flags="S", 
                                                  options=[('MSS', 1460), ('NOP', None)]), 
                          timeout=self.timeout, verbose=0)
            
            if response and response.haslayer(TCP):
                return {
                    'window_size': response[TCP].window,
                    'options': response[TCP].options if hasattr(response[TCP], 'options') else None
                }
            return None
        except Exception:
            return None
    
    async def _fragmentation_test(self):
        """Test fragmentation handling"""
        try:
            # Send fragmented packet
            packet = IP(dst=self.target, flags="MF")/ICMP()
            response = sr1(packet, timeout=self.timeout, verbose=0)
            
            return {
                'fragments_allowed': response is not None,
                'response_type': type(response).__name__ if response else None
            }
        except Exception:
            return None