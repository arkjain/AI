import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_packets: 0,
    anomaly_count: 0,
    active_alerts: 0,
    top_threats: [],
    anomaly_rate: 0.0
  });
  const [alerts, setAlerts] = useState([]);
  const [packets, setPackets] = useState([]);
  const [isMonitoring, setIsMonitoring] = useState(false);
  const [loading, setLoading] = useState(true);

  // Fetch statistics
  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/statistics`);
      setStats(response.data);
    } catch (error) {
      console.error("Error fetching stats:", error);
    }
  };

  // Fetch active alerts
  const fetchAlerts = async () => {
    try {
      const response = await axios.get(`${API}/alerts/active`);
      setAlerts(response.data);
    } catch (error) {
      console.error("Error fetching alerts:", error);
    }
  };

  // Fetch recent packets
  const fetchPackets = async () => {
    try {
      const response = await axios.get(`${API}/packets/recent?limit=20`);
      setPackets(response.data);
    } catch (error) {
      console.error("Error fetching packets:", error);
    }
  };

  // Check monitoring status
  const checkMonitoringStatus = async () => {
    try {
      const response = await axios.get(`${API}/monitoring/status`);
      setIsMonitoring(response.data.monitoring);
    } catch (error) {
      console.error("Error checking monitoring status:", error);
    }
  };

  // Start monitoring
  const startMonitoring = async () => {
    try {
      await axios.post(`${API}/monitoring/start`);
      setIsMonitoring(true);
    } catch (error) {
      console.error("Error starting monitoring:", error);
    }
  };

  // Stop monitoring
  const stopMonitoring = async () => {
    try {
      await axios.post(`${API}/monitoring/stop`);
      setIsMonitoring(false);
    } catch (error) {
      console.error("Error stopping monitoring:", error);
    }
  };

  // Resolve alert
  const resolveAlert = async (alertId) => {
    try {
      await axios.put(`${API}/alerts/${alertId}/resolve`);
      fetchAlerts(); // Refresh alerts
    } catch (error) {
      console.error("Error resolving alert:", error);
    }
  };

  // Initial data load
  useEffect(() => {
    const loadInitialData = async () => {
      setLoading(true);
      await Promise.all([
        fetchStats(),
        fetchAlerts(),
        fetchPackets(),
        checkMonitoringStatus()
      ]);
      setLoading(false);
    };

    loadInitialData();
  }, []);

  // Auto-refresh data when monitoring
  useEffect(() => {
    let interval;
    if (isMonitoring) {
      interval = setInterval(() => {
        fetchStats();
        fetchAlerts();
        fetchPackets();
      }, 5000); // Refresh every 5 seconds
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isMonitoring]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading AI Threat Detection System...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="w-8 h-8 bg-red-600 rounded-lg flex items-center justify-center">
              <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
            </div>
            <h1 className="text-2xl font-bold">AI Threat Detection System</h1>
          </div>
          
          <div className="flex items-center space-x-4">
            <div className={`px-3 py-1 rounded-full text-sm font-medium ${
              isMonitoring ? 'bg-green-600 text-white' : 'bg-gray-600 text-gray-300'
            }`}>
              {isMonitoring ? '● MONITORING' : '○ STOPPED'}
            </div>
            
            <button
              onClick={isMonitoring ? stopMonitoring : startMonitoring}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                isMonitoring 
                  ? 'bg-red-600 hover:bg-red-700 text-white' 
                  : 'bg-green-600 hover:bg-green-700 text-white'
              }`}
            >
              {isMonitoring ? 'Stop Monitoring' : 'Start Monitoring'}
            </button>
          </div>
        </div>
      </header>

      <div className="p-6">
        {/* Statistics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-sm font-medium text-gray-400 mb-2">Total Packets</h3>
            <p className="text-3xl font-bold text-blue-400">{stats.total_packets.toLocaleString()}</p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-sm font-medium text-gray-400 mb-2">Anomalies Detected</h3>
            <p className="text-3xl font-bold text-yellow-400">{stats.anomaly_count.toLocaleString()}</p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-sm font-medium text-gray-400 mb-2">Active Alerts</h3>
            <p className="text-3xl font-bold text-red-400">{stats.active_alerts}</p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-sm font-medium text-gray-400 mb-2">Anomaly Rate</h3>
            <p className="text-3xl font-bold text-orange-400">{stats.anomaly_rate}%</p>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Active Alerts */}
          <div className="bg-gray-800 rounded-lg border border-gray-700">
            <div className="px-6 py-4 border-b border-gray-700">
              <h2 className="text-xl font-bold text-red-400">Active Threat Alerts</h2>
            </div>
            <div className="p-6">
              {alerts.length === 0 ? (
                <p className="text-gray-400 text-center py-8">No active alerts</p>
              ) : (
                <div className="space-y-4 max-h-96 overflow-y-auto">
                  {alerts.map((alert) => (
                    <div key={alert.id} className="bg-gray-700 rounded-lg p-4 border-l-4 border-red-500">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-2">
                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                              alert.severity === 'critical' ? 'bg-red-600 text-white' :
                              alert.severity === 'high' ? 'bg-orange-600 text-white' :
                              alert.severity === 'medium' ? 'bg-yellow-600 text-black' :
                              'bg-blue-600 text-white'
                            }`}>
                              {alert.severity.toUpperCase()}
                            </span>
                            <span className="text-xs text-gray-400">
                              {new Date(alert.timestamp).toLocaleString()}
                            </span>
                          </div>
                          <p className="text-white font-medium mb-1">{alert.description}</p>
                          <p className="text-sm text-gray-400">
                            Source: {alert.src_ip} {alert.dst_ip && `→ ${alert.dst_ip}`}
                          </p>
                          {alert.details.anomaly_score && (
                            <p className="text-sm text-yellow-400">
                              Anomaly Score: {(alert.details.anomaly_score * 100).toFixed(1)}%
                            </p>
                          )}
                        </div>
                        <button
                          onClick={() => resolveAlert(alert.id)}
                          className="ml-4 px-3 py-1 bg-green-600 hover:bg-green-700 text-white text-sm rounded transition-colors"
                        >
                          Resolve
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Recent Network Activity */}
          <div className="bg-gray-800 rounded-lg border border-gray-700">
            <div className="px-6 py-4 border-b border-gray-700">
              <h2 className="text-xl font-bold text-blue-400">Recent Network Activity</h2>
            </div>
            <div className="p-6">
              {packets.length === 0 ? (
                <p className="text-gray-400 text-center py-8">No network activity</p>
              ) : (
                <div className="space-y-3 max-h-96 overflow-y-auto">
                  {packets.map((packet) => (
                    <div key={packet.id} className={`bg-gray-700 rounded-lg p-3 ${
                      packet.is_anomaly ? 'border-l-4 border-red-500' : 'border-l-4 border-green-500'
                    }`}>
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-1">
                            <span className="text-sm font-mono text-gray-300">
                              {packet.src_ip}:{packet.src_port}
                            </span>
                            <span className="text-gray-500">→</span>
                            <span className="text-sm font-mono text-gray-300">
                              {packet.dst_ip}:{packet.dst_port}
                            </span>
                            <span className={`px-2 py-1 rounded text-xs font-medium ${
                              packet.protocol === 'TCP' ? 'bg-blue-600 text-white' :
                              packet.protocol === 'UDP' ? 'bg-green-600 text-white' :
                              'bg-purple-600 text-white'
                            }`}>
                              {packet.protocol}
                            </span>
                          </div>
                          <div className="flex items-center space-x-4 text-xs text-gray-400">
                            <span>Size: {packet.packet_size}B</span>
                            <span>{new Date(packet.timestamp).toLocaleTimeString()}</span>
                            {packet.is_anomaly && (
                              <span className="text-red-400 font-medium">
                                ⚠ Anomaly ({(packet.anomaly_score * 100).toFixed(1)}%)
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Top Threat Sources */}
        {stats.top_threats.length > 0 && (
          <div className="mt-6 bg-gray-800 rounded-lg border border-gray-700">
            <div className="px-6 py-4 border-b border-gray-700">
              <h2 className="text-xl font-bold text-orange-400">Top Threat Sources</h2>
            </div>
            <div className="p-6">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {stats.top_threats.map((threat, index) => (
                  <div key={threat.ip} className="bg-gray-700 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-red-400">{threat.ip}</span>
                      <span className="text-sm bg-red-600 text-white px-2 py-1 rounded">
                        #{index + 1}
                      </span>
                    </div>
                    <p className="text-sm text-gray-400 mt-2">
                      {threat.threat_count} anomalous packets
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <Dashboard />
    </div>
  );
}

export default App;