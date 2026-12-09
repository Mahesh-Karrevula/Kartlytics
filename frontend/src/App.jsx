import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';

import ExecutiveOverview from './pages/ExecutiveOverview';
import DemandForecast from './pages/DemandForecast';
import CustomerIntelligence from './pages/CustomerIntelligence';
import InventoryRisk from './pages/InventoryRisk';
import Recommendations from './pages/Recommendations';
import AlertsCenter from './pages/AlertsCenter';
import { fetchLiveAlerts, simulateLiveOrders } from './api';
import './App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [dataSource, setDataSource] = useState('all'); // 'all' | 'olist' | 'synthetic'
  const [alertCounts, setAlertCounts] = useState({ total: 0, critical: 0 });
  const [simulating, setSimulating] = useState(false);
  const [refreshNonce, setRefreshNonce] = useState(0);

  const loadAlertCounts = async () => {
    try {
      const res = await fetchLiveAlerts();
      const active = (res.alerts || []).filter(a => a.status !== 'Resolved');
      const critical = active.filter(a => a.severity === 'Critical');
      setAlertCounts({ total: active.length, critical: critical.length });
    } catch {
      // ignore if backend not ready
    }
  };

  useEffect(() => {
    loadAlertCounts();
  }, [refreshNonce]);

  const handleSimulateOrders = async () => {
    try {
      setSimulating(true);
      await simulateLiveOrders(5);
      setRefreshNonce(n => n + 1);
    } catch (err) {
      console.error('Failed to simulate orders:', err);
    } finally {
      setSimulating(false);
    }
  };

  return (
    <div className="app-layout">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} alertCount={alertCounts.total} />

      <div className="app-main-wrapper">
        <Header
          activeTab={activeTab}
          onNavigate={setActiveTab}
          criticalAlertsCount={alertCounts.critical}
          dataSource={dataSource}
          onChangeSource={setDataSource}
          onSimulate={handleSimulateOrders}
          simulating={simulating}
        />

        <main className="app-content">
          {activeTab === 'overview' && (
            <ExecutiveOverview onNavigate={setActiveTab} dataSource={dataSource} refreshNonce={refreshNonce} />
          )}
          {activeTab === 'forecast' && <DemandForecast />}
          {activeTab === 'customers' && <CustomerIntelligence />}
          {activeTab === 'inventory' && <InventoryRisk dataSource={dataSource} refreshNonce={refreshNonce} />}
          {activeTab === 'recommendations' && <Recommendations />}
          {activeTab === 'alerts-center' && <AlertsCenter onNavigate={setActiveTab} />}
        </main>
      </div>
    </div>
  );
}
