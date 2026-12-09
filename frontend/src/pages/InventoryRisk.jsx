import React, { useState, useEffect } from 'react';
import { 
  Boxes, 
  AlertTriangle, 
  CheckCircle2, 
  RefreshCw, 
  Search, 
  ShoppingCart,
  Clock
} from 'lucide-react';
import { fetchInventoryRisk } from '../api';

export default function InventoryRisk({ dataSource = 'all', refreshNonce = 0 }) {
  const [report, setReport] = useState(null);
  const [filterRisk, setFilterRisk] = useState('');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [reorderedSkus, setReorderedSkus] = useState({});

  useEffect(() => {
    loadData();
  }, [dataSource, refreshNonce]);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchInventoryRisk(dataSource);
      setReport(res);
    } catch (err) {
      console.error('Failed to fetch inventory risk report', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePO = (sku) => {
    setReorderedSkus(prev => ({ ...prev, [sku]: true }));
  };

  const filteredItems = (report?.inventory || []).filter(item => {
    if (filterRisk && item.risk_status !== filterRisk) return false;
    if (search) {
      const q = search.toLowerCase();
      return item.title.toLowerCase().includes(q) || item.sku.toLowerCase().includes(q) || item.category.toLowerCase().includes(q);
    }
    return true;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Inventory Health & Depletion Risk</h1>
          <p className="page-subtitle">
            60-day depletion velocity (SKU ≥ 5 units or category fallback). Note: Olist lacks stock columns, so initial stock &amp; reorder points are simulated.
          </p>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid-cards">
        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Monitored SKUs</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            {report?.summary?.total_skus || 0}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Active product variants</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--status-danger-text)', fontWeight: 500 }}>Critical Stockout Risk</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-danger-text)', marginTop: '4px' }} className="font-mono">
            {report?.summary?.critical_stockout_skus || 0} <span style={{ fontSize: '12px', fontWeight: 400 }}>SKUs</span>
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Depleting within &le; 7 days</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--status-warning-text)', fontWeight: 500 }}>Reorder Advisory</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-warning-text)', marginTop: '4px' }} className="font-mono">
            {report?.summary?.warning_skus || 0} <span style={{ fontSize: '12px', fontWeight: 400 }}>SKUs</span>
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Depleting in 8 to 21 days</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Total Inventory Valuation</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-success-text)', marginTop: '4px' }} className="font-mono">
            ${(report?.summary?.total_inventory_valuation || 0).toLocaleString()}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>At unit landed cost basis</div>
        </div>
      </div>

      {/* Inventory SKU Table Card */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="section-title">SKU Stock Velocity & Replenishment Queue</div>
            <div className="section-subtitle">Ranked by run-out urgency and burn-rate velocity</div>
          </div>

          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <div style={{ position: 'relative' }}>
              <input
                type="text"
                placeholder="Filter SKU or title..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="input-control"
                style={{ paddingLeft: '28px', width: '200px', fontSize: '12px' }}
              />
              <Search size={13} color="var(--text-tertiary)" style={{ position: 'absolute', left: '9px', top: '50%', transform: 'translateY(-50%)' }} />
            </div>

            <select
              value={filterRisk}
              onChange={(e) => setFilterRisk(e.target.value)}
              className="select-control"
              style={{ fontSize: '12px' }}
            >
              <option value="">All Statuses</option>
              <option value="Critical">Critical (&le; 7 Days)</option>
              <option value="Warning">Warning (8-21 Days)</option>
              <option value="Healthy">Healthy (&gt; 21 Days)</option>
            </select>
          </div>
        </div>

        <div className="card-body" style={{ padding: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Product</th>
                <th>Category</th>
                <th style={{ textAlign: 'right' }}>Stock on Hand</th>
                <th style={{ textAlign: 'right' }}>Burn Rate</th>
                <th style={{ textAlign: 'right' }}>Run-out Time</th>
                <th>Status</th>
                <th style={{ textAlign: 'right' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {filteredItems.slice(0, 15).map((item) => {
                const isReordered = reorderedSkus[item.sku];
                return (
                  <tr key={item.product_id}>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <div>
                          <div style={{ fontWeight: 500, color: 'var(--text-primary)', fontSize: '13px' }}>{item.title}</div>
                          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }} className="font-mono">{item.sku} • ${item.price}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className="badge badge-neutral">{item.category}</span>
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      <div style={{ fontWeight: 600, color: item.stock_quantity <= item.reorder_point ? 'var(--status-danger-text)' : 'var(--text-primary)' }} className="font-mono">
                        {item.stock_quantity}
                      </div>
                      <div style={{ fontSize: '10px', color: 'var(--text-tertiary)' }}>Reorder at: {item.reorder_point}</div>
                    </td>
                    <td style={{ textAlign: 'right', color: 'var(--text-secondary)' }} className="font-mono">
                      {item.daily_burn_rate}/day
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      <span style={{
                        fontWeight: 600,
                        color: item.days_remaining <= 7 ? 'var(--status-danger-text)' : (item.days_remaining <= 21 ? 'var(--status-warning-text)' : 'var(--status-success-text)')
                      }} className="font-mono">
                        {item.days_remaining}d
                      </span>
                    </td>
                    <td>
                      <span className={`badge ${item.risk_status === 'Critical' ? 'badge-danger' : (item.risk_status === 'Warning' ? 'badge-warning' : 'badge-success')}`}>
                        {item.stockout_probability_pct}% Risk
                      </span>
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      {item.recommended_reorder_qty > 0 ? (
                        <button
                          onClick={() => handleCreatePO(item.sku)}
                          disabled={isReordered}
                          className="btn-secondary"
                          style={{
                            fontSize: '11px',
                            padding: '4px 9px',
                            color: isReordered ? 'var(--status-success-text)' : 'var(--text-primary)'
                          }}
                        >
                          {isReordered ? (
                            <>
                              <CheckCircle2 size={12} color="var(--status-success-text)" /> PO Sent
                            </>
                          ) : (
                            <>
                              <ShoppingCart size={12} /> Reorder +{item.recommended_reorder_qty}
                            </>
                          )}
                        </button>
                      ) : (
                        <span style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>Optimal</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
