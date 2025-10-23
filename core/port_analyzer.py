import asyncio
import socket
from concurrent.futures import ThreadPoolExecutor
from scapy.all import *

class PortAnalyzer:
    def __init__(self, target):
        self.target = target
        self.open_ports = []
        self.closed_ports = []
        self.filtered_ports = []
    
    async def scan_ports(self, port_range):
        """Comprehensive port scanning with firewall detection"""
        print(f"[+] Scanning ports {port_range}...")
        
        ports = self._parse_port_range(port_range)
        
        # Perform different scan types
        results = {
            'tcp_connect': await self._tcp_connect_scan(ports),
            'syn_scan': await self._syn_scan(ports),
            'udp_scan': await self._udp_scan(ports[:50]),  # Limit UDP scan
            'analysis': self._analyze_results()
        }
        
        return results
    
    def _parse_port_range(self, port_range):
        """Parse port range string into list of ports"""
        if '-' in port_range:
            start, end = map(int, port_range.split('-'))
            return list(range(start, end + 1))
        elif ',' in port_range:
            return [int(p.strip()) for p in port_range.split(',')]
        else:
            return [int(port_range)]
    
    async def _tcp_connect_scan(self, ports):
        """TCP Connect scan"""
        print("  [+] TCP Connect scan...")
        
        async def scan_port(port):
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(self.target, port),
                    timeout=3
                )
                writer.close()
                await writer.wait_closed()
                return port, 'open'
            except (asyncio.TimeoutError, ConnectionRefusedError):
                return port, 'closed'
            except Exception:
                return port, 'filtered'
        
        # Limit concurrent connections
        semaphore = asyncio.Semaphore(50)
        
        async def scan_with_semaphore(port):
            async with semaphore:
                return await scan_port(port)
        
        tasks = [scan_with_semaphore(port) for port in ports]
        results = await asyncio.gather(*tasks)
        
        tcp_results = {}
        for port, status in results:
            tcp_results[port] = status
            if status == 'open':
                self.open_ports.append(port)
            elif status == 'closed':
                self.closed_ports.append(port)
            else:
                self.filtered_ports.append(port)
        
        return tcp_results
    
    async def _syn_scan(self, ports):
        """SYN scan using Scapy"""
        print("  [+] SYN scan...")
        
        syn_results = {}
        
        for port in ports[:100]:  # Limit for demo
            try:
                response = sr1(IP(dst=self.target)/TCP(dport=port, flags="S"), 
                              timeout=2, verbose=0)
                
                if response:
                    if response.haslayer(TCP):
                        if response[TCP].flags == 18:  # SYN-ACK
                            syn_results[port] = 'open'
                        elif response[TCP].flags == 4:  # RST
                            syn_results[port] = 'closed'
                    elif response.haslayer(ICMP):
                        syn_results[port] = 'filtered'
                else:
                    syn_results[port] = 'filtered'
                    
            except Exception:
                syn_results[port] = 'error'
        
        return syn_results
    
    async def _udp_scan(self, ports):
        """UDP scan"""
        print("  [+] UDP scan...")
        
        udp_results = {}
        
        for port in ports:
            try:
                response = sr1(IP(dst=self.target)/UDP(dport=port), 
                              timeout=3, verbose=0)
                
                if response:
                    if response.haslayer(ICMP):
                        if response[ICMP].type == 3 and response[ICMP].code == 3:
                            udp_results[port] = 'closed'
                        else:
                            udp_results[port] = 'filtered'
                    else:
                        udp_results[port] = 'open'
                else:
                    udp_results[port] = 'open|filtered'
                    
            except Exception:
                udp_results[port] = 'error'
        
        return udp_results
    
    def _analyze_results(self):
        """Analyze scan results for firewall indicators"""
        total_ports = len(self.open_ports) + len(self.closed_ports) + len(self.filtered_ports)
        
        if total_ports == 0:
            return {'firewall_likelihood': 'unknown'}
        
        filtered_ratio = len(self.filtered_ports) / total_ports
        
        analysis = {
            'total_scanned': total_ports,
            'open_count': len(self.open_ports),
            'closed_count': len(self.closed_ports),
            'filtered_count': len(self.filtered_ports),
            'filtered_ratio': filtered_ratio,
            'firewall_likelihood': 'high' if filtered_ratio > 0.7 else 
                                 'medium' if filtered_ratio > 0.3 else 'low'
        }
        
        return analysis