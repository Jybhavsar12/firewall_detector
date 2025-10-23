#!/usr/bin/env python3
"""Stealth scanning techniques"""

import random
import time
from scapy.all import *

class StealthScanner:
    def __init__(self, target):
        self.target = target
    
    def syn_scan(self, port):
        """SYN stealth scan"""
        response = sr1(IP(dst=self.target)/TCP(dport=port, flags="S"), 
                      timeout=1, verbose=0)
        if response and response[TCP].flags == 18:  # SYN-ACK
            return True
        return False
    
    def fragmented_scan(self, port):
        """Fragmented packet scan"""
        packet = IP(dst=self.target, frag=1)/TCP(dport=port, flags="S")
        send(packet, verbose=0)
        time.sleep(0.1)
    
    def decoy_scan(self, port, decoys=None):
        """Decoy scanning with multiple source IPs"""
        if not decoys:
            decoys = [f"192.168.1.{random.randint(1,254)}" for _ in range(3)]
        
        for decoy in decoys:
            send(IP(src=decoy, dst=self.target)/TCP(dport=port, flags="S"), 
                 verbose=0)
        
        # Send real scan
        response = sr1(IP(dst=self.target)/TCP(dport=port, flags="S"), 
                      timeout=1, verbose=0)
        return response is not None
