import json
from datetime import datetime
from pathlib import Path

class ReportGenerator:
    def __init__(self):
        self.report_template = {
            'scan_info': {},
            'firewall_detection': {},
            'port_analysis': {},
            'stealth_results': {},
            'recommendations': []
        }
    
    def generate_report(self, results, output_file):
        """Generate comprehensive security report"""
        report = self.report_template.copy()
        
        # Scan information
        report['scan_info'] = {
            'timestamp': datetime.now().isoformat(),
            'target': results.get('target', 'unknown'),
            'scan_type': 'firewall_detection'
        }
        
        # Firewall detection results
        if 'firewall_detected' in results:
            report['firewall_detection'] = results['firewall_detected']
        
        # Port analysis
        if 'port_scan' in results:
            report['port_analysis'] = results['port_scan']
        
        # Stealth scan results
        if 'stealth_scan' in results:
            report['stealth_results'] = results['stealth_scan']
        
        # Fingerprinting
        if 'fingerprint' in results:
            report['fingerprint'] = results['fingerprint']
        
        # Generate recommendations
        report['recommendations'] = self._generate_recommendations(results)
        
        # Save report
        output_path = Path(output_file)
        if output_path.suffix.lower() == '.json':
            self._save_json_report(report, output_path)
        else:
            self._save_text_report(report, output_path)
    
    def _generate_recommendations(self, results):
        """Generate security recommendations based on results"""
        recommendations = []
        
        if results.get('firewall_detected', {}).get('detected'):
            recommendations.append("✅ Firewall detected - Good security posture")
        else:
            recommendations.append("⚠️ No firewall detected - Consider implementing network filtering")
        
        port_analysis = results.get('port_scan', {}).get('analysis', {})
        if port_analysis.get('open_count', 0) > 10:
            recommendations.append("⚠️ Many open ports detected - Review and close unnecessary services")
        
        if port_analysis.get('filtered_ratio', 0) < 0.3:
            recommendations.append("⚠️ Low port filtering - Consider stricter firewall rules")
        
        return recommendations
    
    def _save_json_report(self, report, output_path):
        """Save report as JSON"""
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
    
    def _save_text_report(self, report, output_path):
        """Save report as text"""
        with open(output_path, 'w') as f:
            f.write("FIREWALL DETECTION REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            # Scan info
            f.write(f"Scan Date: {report['scan_info'].get('timestamp', 'N/A')}\n")
            f.write(f"Target: {report['scan_info'].get('target', 'N/A')}\n\n")
            
            # Firewall detection
            fw_detected = report['firewall_detection'].get('detected', False)
            f.write(f"Firewall Detected: {'YES' if fw_detected else 'NO'}\n\n")
            
            # Port analysis summary
            port_analysis = report['port_analysis'].get('analysis', {})
            f.write("PORT ANALYSIS SUMMARY:\n")
            f.write(f"  Open Ports: {port_analysis.get('open_count', 0)}\n")
            f.write(f"  Closed Ports: {port_analysis.get('closed_count', 0)}\n")
            f.write(f"  Filtered Ports: {port_analysis.get('filtered_count', 0)}\n")
            f.write(f"  Firewall Likelihood: {port_analysis.get('firewall_likelihood', 'unknown').upper()}\n\n")
            
            # Recommendations
            f.write("RECOMMENDATIONS:\n")
            for rec in report['recommendations']:
                f.write(f"  {rec}\n")