#!/usr/bin/env python3
"""
Comprehensive Backend Testing for AI Threat Detection System
Tests all backend API endpoints and functionality
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Dict, List, Any

# Configuration
BASE_URL = "https://smart-threat-detect.preview.emergentagent.com/api"
TIMEOUT = 30

class ThreatDetectionTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.timeout = TIMEOUT
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, message: str, details: Dict = None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "details": details or {}
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        if details:
            print(f"   Details: {json.dumps(details, indent=2)}")
        print()

    def test_api_health(self):
        """Test basic API health check"""
        try:
            response = self.session.get(f"{BASE_URL}/")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "status" in data:
                    self.log_test("API Health Check", True, 
                                f"API is running: {data['message']}", data)
                    return True
                else:
                    self.log_test("API Health Check", False, 
                                "Invalid response format", {"response": data})
                    return False
            else:
                self.log_test("API Health Check", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("API Health Check", False, f"Connection error: {str(e)}")
            return False

    def test_monitoring_control(self):
        """Test monitoring start/stop/status endpoints"""
        success_count = 0
        
        # Test initial status
        try:
            response = self.session.get(f"{BASE_URL}/monitoring/status")
            if response.status_code == 200:
                status_data = response.json()
                self.log_test("Monitoring Status Check", True, 
                            f"Initial monitoring status: {status_data.get('monitoring', 'unknown')}", 
                            status_data)
                success_count += 1
            else:
                self.log_test("Monitoring Status Check", False, 
                            f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test("Monitoring Status Check", False, f"Error: {str(e)}")

        # Test start monitoring
        try:
            response = self.session.post(f"{BASE_URL}/monitoring/start")
            if response.status_code == 200:
                start_data = response.json()
                self.log_test("Start Monitoring", True, 
                            f"Monitoring started: {start_data.get('message', 'No message')}", 
                            start_data)
                success_count += 1
            else:
                self.log_test("Start Monitoring", False, 
                            f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test("Start Monitoring", False, f"Error: {str(e)}")

        # Wait a moment and check status again
        time.sleep(2)
        try:
            response = self.session.get(f"{BASE_URL}/monitoring/status")
            if response.status_code == 200:
                status_data = response.json()
                is_monitoring = status_data.get('monitoring', False)
                self.log_test("Monitoring Status After Start", is_monitoring, 
                            f"Monitoring active: {is_monitoring}", status_data)
                if is_monitoring:
                    success_count += 1
            else:
                self.log_test("Monitoring Status After Start", False, 
                            f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test("Monitoring Status After Start", False, f"Error: {str(e)}")

        return success_count >= 2

    def test_data_generation(self):
        """Test data generation by waiting for packets"""
        print("⏳ Waiting 15 seconds for data generation...")
        time.sleep(15)
        
        try:
            response = self.session.get(f"{BASE_URL}/packets/recent?limit=50")
            if response.status_code == 200:
                packets = response.json()
                packet_count = len(packets)
                
                if packet_count > 0:
                    # Analyze packet data
                    anomaly_count = sum(1 for p in packets if p.get('is_anomaly', False))
                    avg_anomaly_score = sum(p.get('anomaly_score', 0) for p in packets) / packet_count
                    
                    details = {
                        "total_packets": packet_count,
                        "anomaly_count": anomaly_count,
                        "anomaly_rate": f"{(anomaly_count/packet_count)*100:.1f}%",
                        "avg_anomaly_score": f"{avg_anomaly_score:.3f}",
                        "sample_packet": packets[0] if packets else None
                    }
                    
                    self.log_test("Data Generation", True, 
                                f"Generated {packet_count} packets with {anomaly_count} anomalies", 
                                details)
                    return True
                else:
                    self.log_test("Data Generation", False, 
                                "No packets generated after 15 seconds")
                    return False
            else:
                self.log_test("Data Generation", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Data Generation", False, f"Error: {str(e)}")
            return False

    def test_lstm_anomaly_detection(self):
        """Test LSTM anomaly detection functionality"""
        try:
            response = self.session.get(f"{BASE_URL}/packets/recent?limit=100")
            if response.status_code != 200:
                self.log_test("LSTM Anomaly Detection", False, 
                            f"Failed to get packets: HTTP {response.status_code}")
                return False
                
            packets = response.json()
            if not packets:
                self.log_test("LSTM Anomaly Detection", False, 
                            "No packets available for analysis")
                return False

            # Analyze anomaly detection results
            total_packets = len(packets)
            anomaly_packets = [p for p in packets if p.get('is_anomaly', False)]
            high_score_packets = [p for p in packets if p.get('anomaly_score', 0) > 0.8]
            
            # Check if anomaly scores are realistic
            scores = [p.get('anomaly_score', 0) for p in packets]
            min_score = min(scores)
            max_score = max(scores)
            avg_score = sum(scores) / len(scores)
            
            details = {
                "total_packets": total_packets,
                "anomaly_count": len(anomaly_packets),
                "high_score_count": len(high_score_packets),
                "score_range": f"{min_score:.3f} - {max_score:.3f}",
                "avg_score": f"{avg_score:.3f}",
                "anomaly_rate": f"{(len(anomaly_packets)/total_packets)*100:.1f}%"
            }
            
            # Validation criteria
            has_anomalies = len(anomaly_packets) > 0
            has_score_variation = max_score > min_score
            reasonable_anomaly_rate = 0 < (len(anomaly_packets)/total_packets) < 0.5
            
            success = has_anomalies and has_score_variation and reasonable_anomaly_rate
            
            message = "LSTM model producing realistic anomaly scores and detections"
            if not has_anomalies:
                message = "No anomalies detected - may indicate model issue"
            elif not reasonable_anomaly_rate:
                message = f"Anomaly rate {details['anomaly_rate']} seems unrealistic"
            elif not has_score_variation:
                message = "No score variation - model may not be working properly"
                
            self.log_test("LSTM Anomaly Detection", success, message, details)
            return success
            
        except Exception as e:
            self.log_test("LSTM Anomaly Detection", False, f"Error: {str(e)}")
            return False

    def test_statistics_endpoint(self):
        """Test statistics endpoint"""
        try:
            response = self.session.get(f"{BASE_URL}/statistics")
            if response.status_code == 200:
                stats = response.json()
                
                required_fields = ['total_packets', 'anomaly_count', 'active_alerts', 
                                 'top_threats', 'anomaly_rate']
                missing_fields = [field for field in required_fields if field not in stats]
                
                if missing_fields:
                    self.log_test("Statistics Endpoint", False, 
                                f"Missing required fields: {missing_fields}", stats)
                    return False
                
                # Validate data consistency
                total_packets = stats.get('total_packets', 0)
                anomaly_count = stats.get('anomaly_count', 0)
                calculated_rate = (anomaly_count / total_packets * 100) if total_packets > 0 else 0
                reported_rate = stats.get('anomaly_rate', 0)
                
                rate_consistent = abs(calculated_rate - reported_rate) < 1.0  # Allow 1% difference
                
                details = {
                    "statistics": stats,
                    "calculated_anomaly_rate": f"{calculated_rate:.2f}%",
                    "rate_consistent": rate_consistent
                }
                
                success = total_packets > 0 and rate_consistent
                message = f"Statistics show {total_packets} packets, {anomaly_count} anomalies ({reported_rate}% rate)"
                
                self.log_test("Statistics Endpoint", success, message, details)
                return success
            else:
                self.log_test("Statistics Endpoint", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Statistics Endpoint", False, f"Error: {str(e)}")
            return False

    def test_alerts_functionality(self):
        """Test alert retrieval and management"""
        success_count = 0
        
        # Test getting active alerts
        try:
            response = self.session.get(f"{BASE_URL}/alerts/active")
            if response.status_code == 200:
                active_alerts = response.json()
                self.log_test("Get Active Alerts", True, 
                            f"Retrieved {len(active_alerts)} active alerts", 
                            {"alert_count": len(active_alerts)})
                success_count += 1
                
                # Test alert resolution if alerts exist
                if active_alerts:
                    alert_id = active_alerts[0].get('id')
                    if alert_id:
                        try:
                            resolve_response = self.session.put(f"{BASE_URL}/alerts/{alert_id}/resolve")
                            if resolve_response.status_code == 200:
                                resolve_data = resolve_response.json()
                                self.log_test("Resolve Alert", True, 
                                            f"Alert resolved: {resolve_data.get('message', 'No message')}", 
                                            resolve_data)
                                success_count += 1
                            else:
                                self.log_test("Resolve Alert", False, 
                                            f"HTTP {resolve_response.status_code}: {resolve_response.text}")
                        except Exception as e:
                            self.log_test("Resolve Alert", False, f"Error: {str(e)}")
                else:
                    self.log_test("Resolve Alert", True, "No alerts to resolve (expected)", {})
                    success_count += 1
                    
            else:
                self.log_test("Get Active Alerts", False, 
                            f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test("Get Active Alerts", False, f"Error: {str(e)}")

        # Test getting all alerts
        try:
            response = self.session.get(f"{BASE_URL}/alerts/all")
            if response.status_code == 200:
                all_alerts = response.json()
                self.log_test("Get All Alerts", True, 
                            f"Retrieved {len(all_alerts)} total alerts", 
                            {"alert_count": len(all_alerts)})
                success_count += 1
            else:
                self.log_test("Get All Alerts", False, 
                            f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test("Get All Alerts", False, f"Error: {str(e)}")

        return success_count >= 2

    def test_monitoring_stop(self):
        """Test stopping monitoring"""
        try:
            response = self.session.post(f"{BASE_URL}/monitoring/stop")
            if response.status_code == 200:
                stop_data = response.json()
                self.log_test("Stop Monitoring", True, 
                            f"Monitoring stopped: {stop_data.get('message', 'No message')}", 
                            stop_data)
                
                # Verify monitoring is stopped
                time.sleep(2)
                status_response = self.session.get(f"{BASE_URL}/monitoring/status")
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    is_monitoring = status_data.get('monitoring', True)
                    self.log_test("Verify Monitoring Stopped", not is_monitoring, 
                                f"Monitoring status: {is_monitoring}", status_data)
                    return not is_monitoring
                else:
                    self.log_test("Verify Monitoring Stopped", False, 
                                f"HTTP {status_response.status_code}: {status_response.text}")
                    return False
            else:
                self.log_test("Stop Monitoring", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Stop Monitoring", False, f"Error: {str(e)}")
            return False

    def test_data_reset(self):
        """Test data reset functionality"""
        try:
            response = self.session.delete(f"{BASE_URL}/data/reset")
            if response.status_code == 200:
                reset_data = response.json()
                self.log_test("Data Reset", True, 
                            f"Data reset: {reset_data.get('message', 'No message')}", 
                            reset_data)
                
                # Verify data is reset by checking statistics
                time.sleep(2)
                stats_response = self.session.get(f"{BASE_URL}/statistics")
                if stats_response.status_code == 200:
                    stats = stats_response.json()
                    total_packets = stats.get('total_packets', -1)
                    self.log_test("Verify Data Reset", total_packets == 0, 
                                f"Packets after reset: {total_packets}", stats)
                    return total_packets == 0
                else:
                    self.log_test("Verify Data Reset", False, 
                                f"HTTP {stats_response.status_code}: {stats_response.text}")
                    return False
            else:
                self.log_test("Data Reset", False, 
                            f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Data Reset", False, f"Error: {str(e)}")
            return False

    def run_comprehensive_test(self):
        """Run all tests in sequence"""
        print("🚀 Starting Comprehensive AI Threat Detection System Backend Tests")
        print(f"🔗 Testing API at: {BASE_URL}")
        print("=" * 80)
        
        test_functions = [
            ("API Health Check", self.test_api_health),
            ("Monitoring Control", self.test_monitoring_control),
            ("Data Generation", self.test_data_generation),
            ("LSTM Anomaly Detection", self.test_lstm_anomaly_detection),
            ("Statistics Endpoint", self.test_statistics_endpoint),
            ("Alerts Functionality", self.test_alerts_functionality),
            ("Stop Monitoring", self.test_monitoring_stop),
            ("Data Reset", self.test_data_reset)
        ]
        
        passed_tests = 0
        total_tests = len(test_functions)
        
        for test_name, test_func in test_functions:
            print(f"🧪 Running {test_name}...")
            try:
                success = test_func()
                if success:
                    passed_tests += 1
            except Exception as e:
                print(f"❌ CRITICAL ERROR in {test_name}: {str(e)}")
            
            print("-" * 40)
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"✅ Passed: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! The AI Threat Detection System is working correctly.")
        elif passed_tests >= total_tests * 0.8:
            print("⚠️  Most tests passed. Minor issues detected.")
        else:
            print("❌ CRITICAL ISSUES detected. System needs attention.")
        
        print("\n📋 Detailed Results:")
        for result in self.test_results:
            status = "✅" if result["success"] else "❌"
            print(f"{status} {result['test']}: {result['message']}")
        
        return passed_tests, total_tests

def main():
    """Main test execution"""
    tester = ThreatDetectionTester()
    passed, total = tester.run_comprehensive_test()
    
    # Exit with appropriate code
    if passed == total:
        sys.exit(0)  # All tests passed
    elif passed >= total * 0.8:
        sys.exit(1)  # Minor issues
    else:
        sys.exit(2)  # Critical issues

if __name__ == "__main__":
    main()