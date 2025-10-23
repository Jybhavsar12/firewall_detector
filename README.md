# Firewall Detection System

Advanced network security tool for detecting firewall presence, analyzing filtering rules, and testing evasion techniques.

## Features

- **Firewall Detection**: Multiple detection methods including TCP RST analysis, ICMP filtering, and timing analysis
- **Port Scanning**: TCP Connect, SYN, and UDP scanning with firewall detection
- **Stealth Techniques**: Fragmentation, decoy scanning, timing evasion, and source port manipulation
- **Fingerprinting**: Attempts to identify firewall type and version
- **Comprehensive Reporting**: JSON and text report generation

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Basic firewall detection:
```bash
python main.py 192.168.1.1
```

Advanced scanning with stealth mode:
```bash
python main.py 192.168.1.1 -p 1-1000 -s -o report.json -v
```

## Options

- `-p, --ports`: Port range to scan (default: 1-1000)
- `-t, --timeout`: Connection timeout in seconds (default: 3)
- `-s, --stealth`: Enable stealth scanning techniques
- `-o, --output`: Output report file (JSON or TXT)
- `-v, --verbose`: Enable verbose logging

## Detection Methods

1. **TCP RST Analysis**: Analyzes TCP reset packet characteristics
2. **ICMP Filtering**: Tests selective ICMP type filtering
3. **Port Filtering**: Detects port-based filtering patterns
4. **TTL Analysis**: Examines TTL value inconsistencies
5. **Timing Analysis**: Detects rate limiting and timing patterns

## Stealth Techniques

- **Fragmentation**: Splits packets to evade deep packet inspection
- **Decoy Scanning**: Uses multiple source IPs to mask real scanner
- **Timing Evasion**: Varies packet timing to avoid rate limiting
- **Source Port Manipulation**: Uses common allowed source ports

## Legal Notice

This tool is for educational and authorized security testing purposes only. Always obtain proper authorization before scanning networks you don't own.