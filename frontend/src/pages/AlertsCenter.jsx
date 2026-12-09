import React, { useState, useEffect } from 'react';
import { 
  Bell, AlertTriangle, CheckCircle, Info, 
  Zap, RefreshCw, Radio
} from 'lucide-react';
import { fetchLiveAlerts, resolveLiveAlert } from '../api';

export default function AlertsCenter({ onNavigate }) {
  const [alerts, setAlerts] = useState([]);
  const [filterSeverity, setFilterSeverity] = useState('All');
  const [loading, setLoading] = useState(true);
  const [resolvingId, setResolvingId] = useState(null);
  const [actionSuccessMsg, setActionSuccessMsg] = useState(null);

  const loadAlerts = () => {
    setLoading(true);
    fetchLiveAlerts()
      .then(data => {
        if (data && data.alerts) {
          setAlerts(data.alerts);
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAlerts();
  }, []);

  const handleResolve = async (alertId) => {
    setResolvingId(alertId);
    try {
      const res = await resolveLiveAlert(alertId, 'resolve');
      setActionSuccessMsg(res.message || 'Mitigation step triggered and alert resolved.');
      setTimeout(() => setActionSuccessMsg(null), 5000);
      setAlerts(prev => prev.map(a => a.id === alertId ? { ...a, status: 'Resolved' } : a));
    } catch (e) {
      setAlerts(prev => prev.map(a => a.id === alertId ? { ...a, status: 'Resolved' } : a));
    } finally {
      setResolvingId(null);
    }
  };

  const filteredAlerts = alerts.filter(a => {
    if (filterSeverity === 'All') return true;
    return a.severity === filterSeverity;
  });

  const criticalCount = alerts.filter(a => a.severity === 'Critical' && a.status !== 'Resolved').length;
  const warningCount = alerts.filter(a => a.severity === 'Warning' && a.status !== 'Resolved').length;
  const activeCount = alerts.filter(a => a.status !== 'Resolved').length;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Page Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">
            <span>Instant Alerts & Anomaly Center</span>
            <span className="badge badge-neutral" style={{ fontSize: '11px' }}>
              <span className="status-indicator" style={{ width: '6px', height: '6px' }} />
              Live Stream
            </span>
          </h1>
          <p className="page-subtitle">
            Automated anomaly detection across inventory depletion, checkout friction spikes, churn velocity, and revenue fluctuations.
          </p>
        </div>

        <button
          onClick={loadAlerts}
          disabled={loading}
          className="btn-secondary"
          style={{ fontSize: '12px', padding: '6px 12px' }}
        >
          <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
          <span>Refresh Radar</span>
        </button>
      </div>

      {/* Success Notification */}
      {actionSuccessMsg && (
        <div className="badge badge-success" style={{ padding: '8px 12px', fontSize: '13px', borderRadius: 'var(--radius-md)', width: 'fit-content' }}>
          <CheckCircle size={15} />
          <span>{actionSuccessMsg}</span>
        </div>
      )}

      {/* Status KPI Cards */}
      <div className="grid-cards">
        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Active Anomalies</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            {activeCount}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Continuous telemetry monitoring</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--status-danger-text)', fontWeight: 500 }}>Critical Severity</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: criticalCount > 0 ? 'var(--status-danger-text)' : 'var(--status-success-text)', marginTop: '4px' }} className="font-mono">
            {criticalCount}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>
            {criticalCount > 0 ? 'Immediate action required' : 'Thresholds normal'}
          </div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--status-warning-text)', fontWeight: 500 }}>Warnings & Advisories</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-warning-text)', marginTop: '4px' }} className="font-mono">
            {warningCount}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Monitoring trends</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Auto-Mitigation</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--accent-primary)', marginTop: '4px' }}>
            1-Click Handlers
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Direct resolution actions</div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
        <span style={{ fontSize: '12px', color: 'var(--text-secondary)', marginRight: '4px' }}>Severity:</span>
        <div className="segmented-group">
          {['All', 'Critical', 'Warning', 'Info'].map(s => (
            <button
              key={s}
              onClick={() => setFilterSeverity(s)}
              className={`segmented-item ${filterSeverity === s ? 'active' : ''}`}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Alerts Feed List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        {filteredAlerts.length === 0 ? (
          <div className="card" style={{ padding: '40px', textAlign: 'center', color: 'var(--text-secondary)' }}>
            <CheckCircle size={28} color="var(--status-success-text)" style={{ margin: '0 auto 10px' }} />
            <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-primary)' }}>No Active Anomalies Detected</div>
            <p style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginTop: '4px' }}>All live telemetry signals are within established tolerance boundaries.</p>
          </div>
        ) : (
          filteredAlerts.map(alert => {
            const isResolved = alert.status === 'Resolved';
            const isCrit = alert.severity === 'Critical';
            const isWarn = alert.severity === 'Warning';

            return (
              <div
                key={alert.id}
                className="card"
                style={{
                  padding: '16px 20px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '14px',
                  borderColor: !isResolved && isCrit ? 'var(--status-danger-border)' : !isResolved && isWarn ? 'var(--status-warning-border)' : 'var(--border-subtle)',
                  opacity: isResolved ? 0.6 : 1.0
                }}
              >
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: '14px', maxWidth: '820px' }}>
                  <div style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: 'var(--radius-sm)',
                    backgroundColor: isCrit ? 'var(--status-danger-bg)' : isWarn ? 'var(--status-warning-bg)' : 'var(--status-info-bg)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                    marginTop: '2px'
                  }}>
                    {isCrit ? <AlertTriangle size={16} color="var(--status-danger-text)" /> : isWarn ? <AlertTriangle size={16} color="var(--status-warning-text)" /> : <Info size={16} color="var(--status-info-text)" />}
                  </div>

                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px', flexWrap: 'wrap' }}>
                      <span className={`badge ${isCrit ? 'badge-danger' : isWarn ? 'badge-warning' : 'badge-info'}`}>
                        {alert.severity}
                      </span>
                      <span className="badge badge-neutral">{alert.alert_type}</span>
                      <span style={{ fontSize: '11px', color: 'var(--text-tertiary)' }} className="font-mono">{alert.created_at}</span>
                      {isResolved && (
                        <span className="badge badge-success">
                          Resolved
                        </span>
                      )}
                    </div>

                    <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '3px' }}>
                      {alert.title}
                    </div>
                    <div style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.45 }}>
                      {alert.message}
                    </div>

                    {alert.next_step && !isResolved && (
                      <div style={{
                        marginTop: '8px',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '6px',
                        fontSize: '11px',
                        color: 'var(--text-primary)',
                        backgroundColor: 'var(--bg-app)',
                        border: '1px solid var(--border-subtle)',
                        padding: '4px 8px',
                        borderRadius: 'var(--radius-sm)'
                      }}>
                        <strong style={{ color: 'var(--accent-primary)' }}>Prescription:</strong> {alert.next_step}
                      </div>
                    )}
                  </div>
                </div>

                {!isResolved && (
                  <button
                    onClick={() => handleResolve(alert.id)}
                    disabled={resolvingId === alert.id}
                    className={isCrit ? "btn-primary" : "btn-secondary"}
                    style={{
                      padding: '6px 12px',
                      fontSize: '12px',
                      backgroundColor: isCrit ? 'var(--status-danger-text)' : undefined,
                      borderColor: isCrit ? 'transparent' : undefined
                    }}
                  >
                    {resolvingId === alert.id ? (
                      <RefreshCw size={13} className="animate-spin" />
                    ) : (
                      <Zap size={13} />
                    )}
                    <span>Resolve Incident</span>
                  </button>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
