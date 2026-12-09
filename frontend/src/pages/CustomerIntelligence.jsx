import React, { useState, useEffect } from 'react';
import { 
  Users, 
  Search, 
  RefreshCw,
  TrendingDown,
  Clock,
  DollarSign
} from 'lucide-react';
import { fetchRfmSegments, fetchChurnRiskList } from '../api';

export default function CustomerIntelligence() {
  const [rfmData, setRfmData] = useState(null);
  const [churnList, setChurnList] = useState([]);
  const [selectedRisk, setSelectedRisk] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [selectedRisk]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [rfmRes, churnRes] = await Promise.all([
        fetchRfmSegments(),
        fetchChurnRiskList(50, selectedRisk || null)
      ]);
      setRfmData(rfmRes);
      setChurnList(churnRes.customers || []);
    } catch (err) {
      console.error('Error loading customer intelligence:', err);
    } finally {
      setLoading(false);
    }
  };

  const filteredCustomers = churnList.filter(c => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return c.name.toLowerCase().includes(q) || c.email.toLowerCase().includes(q) || c.customer_id.toLowerCase().includes(q);
  });

  const getRiskBadge = (risk) => {
    if (risk === 'Critical') return <span className="badge badge-danger">Critical Risk</span>;
    if (risk === 'High') return <span className="badge badge-warning">High Risk</span>;
    if (risk === 'Medium') return <span className="badge badge-info">Medium Risk</span>;
    return <span className="badge badge-success">Low Risk</span>;
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Page Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Customer RFM & Churn Intelligence</h1>
          <p className="page-subtitle">
            Recency-Frequency-Monetary segmentation, Poisson churn probability models, and Customer Lifetime Value (CLV) forecasts.
          </p>
        </div>
      </div>

      {/* Summary KPI Bar */}
      <div className="grid-cards">
        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Tracked Customers</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            {rfmData?.summary?.total_customers || 0}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Active database profiles</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--status-danger-text)', fontWeight: 500 }}>Overall Churn Probability</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-danger-text)', marginTop: '4px' }} className="font-mono">
            {rfmData?.summary?.overall_churn_rate_pct || 0}%
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Inter-purchase interval model</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Average Purchase Recency</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            {rfmData?.summary?.avg_recency_days || 0} <span style={{ fontSize: '13px', fontWeight: 400, color: 'var(--text-secondary)' }}>days</span>
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Since last transaction</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--status-success-text)', fontWeight: 500 }}>Predicted CLV Pipeline</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-success-text)', marginTop: '4px' }} className="font-mono">
            ${(rfmData?.summary?.total_pipeline_clv || 0).toLocaleString()}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Total customer asset value</div>
        </div>
      </div>

      {/* RFM Segment Matrix Cards */}
      <div>
        <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '12px' }}>
          RFM Behavioral Cohorts
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(270px, 1fr))', gap: '14px' }}>
          {rfmData?.segments?.map((seg) => (
            <div key={seg.segment} className="card" style={{ padding: '16px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '14px' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <span style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-primary)' }}>{seg.segment}</span>
                  {getRiskBadge(seg.risk_level)}
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', fontSize: '12px' }}>
                  <div>
                    <div style={{ color: 'var(--text-tertiary)', fontSize: '11px' }}>Profiles</div>
                    <div style={{ fontWeight: 600, color: 'var(--text-primary)' }} className="font-mono">{seg.customer_count}</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-tertiary)', fontSize: '11px' }}>Segment Revenue</div>
                    <div style={{ fontWeight: 600, color: 'var(--text-primary)' }} className="font-mono">${Math.round(seg.total_revenue).toLocaleString()}</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-tertiary)', fontSize: '11px' }}>Avg Recency</div>
                    <div style={{ color: 'var(--text-secondary)' }} className="font-mono">{seg.avg_recency_days} days</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-tertiary)', fontSize: '11px' }}>Churn Rate</div>
                    <div style={{ 
                      fontWeight: 600, 
                      color: seg.avg_churn_rate_pct > 50 ? 'var(--status-danger-text)' : 'var(--status-success-text)' 
                    }} className="font-mono">
                      {seg.avg_churn_rate_pct}%
                    </div>
                  </div>
                </div>
              </div>

              <div style={{
                padding: '7px 10px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--bg-app)',
                border: '1px solid var(--border-subtle)',
                fontSize: '11px',
                color: 'var(--text-secondary)',
                lineHeight: 1.4
              }}>
                <strong style={{ color: 'var(--text-primary)' }}>Action:</strong> {seg.recommended_action}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Customer Churn Risk Table */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="section-title">Customer Risk & Retention Queue</div>
            <div className="section-subtitle">Ranked by churn probability score and CLV exposure</div>
          </div>

          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <div style={{ position: 'relative' }}>
              <input
                type="text"
                placeholder="Filter customer or email..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input-control"
                style={{ paddingLeft: '28px', width: '210px', fontSize: '12px' }}
              />
              <Search size={13} color="var(--text-tertiary)" style={{ position: 'absolute', left: '9px', top: '50%', transform: 'translateY(-50%)' }} />
            </div>

            <select
              value={selectedRisk}
              onChange={(e) => setSelectedRisk(e.target.value)}
              className="select-control"
              style={{ fontSize: '12px' }}
            >
              <option value="">All Risk Tiers</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
            </select>
          </div>
        </div>

        <div className="card-body" style={{ padding: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Customer</th>
                <th>Segment</th>
                <th style={{ textAlign: 'right' }}>Recency</th>
                <th style={{ textAlign: 'right' }}>Total Spend</th>
                <th style={{ minWidth: '130px' }}>Churn Probability</th>
                <th style={{ textAlign: 'right' }}>Predicted CLV</th>
                <th>Recommended Action</th>
              </tr>
            </thead>
            <tbody>
              {filteredCustomers.slice(0, 15).map((c) => (
                <tr key={c.customer_id}>
                  <td>
                    <div>
                      <div style={{ fontWeight: 500, color: 'var(--text-primary)', fontSize: '13px' }}>{c.name}</div>
                      <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }} className="font-mono">{c.email}</div>
                    </div>
                  </td>
                  <td>
                    <span className="badge badge-neutral">{c.segment}</span>
                  </td>
                  <td style={{ textAlign: 'right', color: 'var(--text-secondary)' }} className="font-mono">
                    {c.recency_days}d
                  </td>
                  <td style={{ textAlign: 'right', fontWeight: 600 }} className="font-mono">
                    ${c.monetary_total.toLocaleString()}
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <div style={{ width: '50px', height: '4px', backgroundColor: 'var(--bg-surface-raised)', borderRadius: '2px', overflow: 'hidden' }}>
                        <div style={{
                          width: `${c.churn_risk_pct}%`,
                          height: '100%',
                          backgroundColor: c.churn_risk_pct > 70 ? 'var(--status-danger-text)' : (c.churn_risk_pct > 40 ? 'var(--status-warning-text)' : 'var(--status-success-text)'),
                          borderRadius: '2px'
                        }} />
                      </div>
                      <span style={{ 
                        fontWeight: 600, 
                        color: c.churn_risk_pct > 70 ? 'var(--status-danger-text)' : 'var(--text-primary)', 
                        fontSize: '11px' 
                      }} className="font-mono">
                        {c.churn_risk_pct}%
                      </span>
                    </div>
                  </td>
                  <td style={{ textAlign: 'right', fontWeight: 600, color: 'var(--accent-primary)' }} className="font-mono">
                    ${c.predicted_clv.toLocaleString()}
                  </td>
                  <td>
                    <span style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>{c.action}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
