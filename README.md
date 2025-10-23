# 🔥 Firewall Detector Pro

Advanced network security tool for detecting firewall presence, analyzing filtering rules, and testing evasion techniques.

## 🚀 Features

- **🔍 Firewall Detection**: Multiple detection methods including TCP RST analysis, ICMP filtering, and timing analysis
- **🔎 Port Scanning**: TCP Connect, SYN, and UDP scanning with firewall detection
- **🥷 Stealth Techniques**: Fragmentation, decoy scanning, timing evasion, and source port manipulation
- **🌐 Web Interface**: Real-time dashboard with interactive controls
- **📊 Comprehensive Reporting**: JSON and text report generation

## 📦 Installation

```bash
# Clone repository
git clone https://github.com/Jybhavsar12/firewall_detector.git
cd firewall_detector

# Install dependencies
pip3 install -r requirements.txt

# Make executable
chmod +x main.py run.sh
```

## 🎯 Usage

### Web Interface (Recommended)
```bash
python3 main.py --mode web
# Open: http://localhost:5004
```

### Command Line
```bash
# Basic scan
python3 main.py --mode scan --target 192.168.1.1

# Stealth mode
python3 main.py --mode stealth --target example.com
```

## 🔧 Detection Methods

1. **TCP RST Analysis**: Analyzes TCP reset packet characteristics
2. **ICMP Filtering**: Tests selective ICMP type filtering  
3. **Port Filtering**: Detects port-based filtering patterns
4. **TTL Analysis**: Examines TTL value inconsistencies
5. **Timing Analysis**: Detects rate limiting patterns

## ⚖️ Legal Notice

This tool is for educational and authorized security testing purposes only. Always obtain proper authorization before scanning networks you don't own.
