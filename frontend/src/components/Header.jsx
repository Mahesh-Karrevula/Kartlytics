import React from 'react';
import { Bell, ChevronRight, Play, RefreshCw, Database } from 'lucide-react';

export default function Header({
  activeTab,
  onNavigate,
  criticalAlertsCount = 0,
  dataSource = 'all',
  onChangeSource,
  onSimulate,
  simulating = false
}) {
  const tabLabels = {
    overview: 'Executive Overview',
    forecast: 'Demand Forecasting & Seasonality',
    customers: 'Customer RFM & Churn Probability',
    inventory: 'Inventory Health & Depletion Risk',
    recommendations: 'Market Basket Association Rules',
    'alerts-center': 'Anomaly & Threshold Alerts'
  };

  return (
    <header style={{
      height: '56px',
      padding: '0 28px',
      backgroundColor: 'var(--bg-surface)',
      borderBottom: '1px solid var(--border-subtle)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      position: 'sticky',
      top: 0,
      zIndex: 30
    }}>
      {/* Left: Breadcrumbs */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px' }}>
          <span style={{ color: 'var(--text-tertiary)', fontWeight: 500 }}>Commerce Intelligence</span>
          <ChevronRight size={14} color="var(--text-disabled)" />
          <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{tabLabels[activeTab] || 'Dashboard'}</span>
        </div>
      </div>

      {/* Right Controls: Source Separation + Live Stream + Alerts */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Database size={13} color="var(--text-tertiary)" />
          <div className="segmented-group">
            {[
              { id: 'all', label: 'All Data' },
              { id: 'olist', label: 'Olist (Real)' },
              { id: 'synthetic', label: 'Synthetic (Live)' }
            ].map((opt) => (
              <button
                key={opt.id}
                onClick={() => onChangeSource && onChangeSource(opt.id)}
                className={`segmented-item ${dataSource === opt.id ? 'active' : ''}`}
                style={{ fontSize: '11px', padding: '4px 8px' }}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        <button
          onClick={onSimulate}
          disabled={simulating}
          className="btn-secondary"
          style={{ padding: '6px 11px', fontSize: '12px' }}
          title="Generate 5 live synthetic orders using learned Olist patterns"
        >
          {simulating ? <RefreshCw size={13} className="animate-spin" /> : <Play size={13} color="var(--accent-primary)" />}
          <span>{simulating ? 'Streaming...' : '+5 Live Orders'}</span>
        </button>

        <button
          onClick={() => onNavigate && onNavigate('alerts-center')}
          className="btn-secondary"
          style={{ padding: '6px 11px', fontSize: '12px' }}
          title="Open Anomaly Center"
        >
          <Bell size={14} color={criticalAlertsCount > 0 ? 'var(--status-danger-text)' : 'var(--text-secondary)'} />
          <span>Alerts</span>
          {criticalAlertsCount > 0 && (
            <span className="badge badge-danger" style={{ padding: '0 5px', fontSize: '10px', height: '16px' }}>
              {criticalAlertsCount}
            </span>
          )}
        </button>
      </div>
    </header>
  );
}
