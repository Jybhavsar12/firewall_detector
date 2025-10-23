import random
import time
from scapy.all import *

class StealthScanner:
    def __init__(self, target):
        self.target = target
        self.techniques = [
            'fragmentation',
            'decoy_scan',
            'idle_scan',
            'timing_evasion',
            'source_port_manipulation'
        ]
    
    async def stealth_scan(self, port_range):
        """Perform stealth scanning techniques"""
        print("[+] Initiating stealth scan...")
        
        ports = self._parse_port_range(port_range)
        
        results = {}
        for technique in self.techniques:
            print(f"  [+] Testing {technique}...")
            results[technique] = await getattr(self, f'_{technique}')(ports[:20])
        
        return results
    
    def _parse_port_range(self, port_range):
        """Parse port range string"""
        if '-' in port_range:
            start, end = map(int, port_range.split('-'))
            return list(range(start, min(end + 1, start + 100)))  # Limit range
        return [int(port_range)]
    
    async def _fragmentation(self, ports):
        """Fragment packets to evade detection"""
        results = {}
        
        for port in ports[:10]:  # Limit for demo
            try:
                # Create fragmented packet
                packet = IP(dst=self.target, flags="MF", frag=0)/TCP(dport=port, flags="S")
                fragment1 = packet
                fragment2 = IP(dst=self.target, frag=1)/Raw(b"X" * 8)
                
                # Send fragments
                send(fragment1, verbose=0)
                time.sleep(0.1)
                response = sr1(fragment2, timeout=2, verbose=0)
                
                results[port] = 'fragmented_sent'
                
            except Exception as e:
                results[port] = f'error: {str(e)}'
        
        return results
    
    async def _decoy_scan(self, ports):
        """Use decoy IPs to mask real source"""
        results = {}
        
        # Generate decoy IPs
        decoys = [f"192.168.1.{random.randint(1, 254)}" for _ in range(5)]
        
        for port in ports[:10]:
            try:
                # Send from multiple decoy IPs
                for decoy in decoys:
                    packet = IP(src=decoy, dst=self.target)/TCP(dport=port, flags="S")
                    send(packet, verbose=0)
                    time.sleep(0.05)
                
                # Send real packet mixed in
                real_packet = IP(dst=self.target)/TCP(dport=port, flags="S")
                response = sr1(real_packet, timeout=2, verbose=0)
                
                results[port] = 'decoy_scan_completed'
                
            except Exception as e:
                results[port] = f'error: {str(e)}'
        
        return results
    
    async def _idle_scan(self, ports):
        """Simulate idle scan technique"""
        results = {}
        
        # This is a simplified simulation
        for port in ports[:5]:
            try:
                # Simulate zombie host probing
                results[port] = 'idle_scan_simulated'
                time.sleep(0.5)  # Simulate timing
                
            except Exception as e:
                results[port] = f'error: {str(e)}'
        
        return results
    
    async def _timing_evasion(self, ports):
        """Use timing to evade rate limiting"""
        results = {}
        
        for port in ports[:10]:
            try:
                # Random timing between packets
                delay = random.uniform(0.5, 2.0)
                time.sleep(delay)
                
                response = sr1(IP(dst=self.target)/TCP(dport=port, flags="S"), 
                              timeout=3, verbose=0)
                
                results[port] = f'timing_evasion_delay_{delay:.2f}s'
                
            except Exception as e:
                results[port] = f'error: {str(e)}'
        
        return results
    
    async def _source_port_manipulation(self, ports):
        """Manipulate source ports to evade detection"""
        results = {}
        
        # Common source ports that might be allowed
        allowed_sports = [53, 80, 443, 20, 21]
        
        for port in ports[:10]:
            try:
                sport = random.choice(allowed_sports)
                response = sr1(IP(dst=self.target)/TCP(sport=sport, dport=port, flags="S"), 
                              timeout=2, verbose=0)
                
                results[port] = f'source_port_{sport}'
                
            except Exception as e:
                results[port] = f'error: {str(e)}'
        
        return results