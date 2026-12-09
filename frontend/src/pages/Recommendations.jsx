import React, { useState, useEffect } from 'react';
import { 
  ShoppingBag, 
  Plus, 
  ArrowRight, 
  Tag
} from 'lucide-react';
import { fetchMarketBasket } from '../api';

export default function Recommendations() {
  const [basketData, setBasketData] = useState(null);
  const [minLift, setMinLift] = useState(1.5);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [minLift]);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchMarketBasket(minLift);
      setBasketData(res);
    } catch (err) {
      console.error('Failed to load market basket rules:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Market Basket & Cross-Sell Rules</h1>
          <p className="page-subtitle">
            Association rule mining for product co-occurrence, affinity lift scores, and algorithmic bundle discount generation.
          </p>
        </div>

        {/* Lift Threshold Selector */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>Min Lift Score:</span>
          <select
            value={minLift}
            onChange={(e) => setMinLift(parseFloat(e.target.value))}
            className="select-control"
            style={{ fontSize: '12px' }}
          >
            <option value="1.0">Lift &ge; 1.0 (All Associated Pairs)</option>
            <option value="1.5">Lift &ge; 1.5 (High Synergy)</option>
            <option value="2.0">Lift &ge; 2.0 (Strongest Affinity)</option>
          </select>
        </div>
      </div>

      {/* Overview Cards */}
      <div className="grid-cards">
        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Active Association Pairs</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            {basketData?.total_rules || 0}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Statistically validated pairs</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Average Affinity Lift</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--status-success-text)', marginTop: '4px' }} className="font-mono">
            {basketData?.rules?.length
              ? (basketData.rules.reduce((acc, r) => acc + r.metrics.lift, 0) / basketData.rules.length).toFixed(2) + 'x'
              : '0.00x'}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Multiplier vs random chance</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Estimated Cross-Sell Uplift</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--accent-primary)', marginTop: '4px' }} className="font-mono">
            {basketData?.rules?.length
              ? (basketData.rules.reduce((acc, r) => acc + r.metrics.confidence_pct, 0) / basketData.rules.length).toFixed(1) + '%'
              : '0.0%'}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Average rule confidence (Olist)</div>
        </div>
      </div>

      {/* Association Bundles Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '16px' }}>
        {basketData?.rules?.map((rule) => (
          <div key={rule.id} className="card" style={{ padding: '18px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
            {/* Top Score Badge */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span className="badge badge-success">
                Lift: {rule.metrics.lift}x
              </span>
              <span style={{ fontSize: '11px', color: 'var(--text-tertiary)' }} className="font-mono">
                {rule.metrics.co_occurrence_orders} orders • {rule.metrics.confidence_pct}% conf
              </span>
            </div>

            {/* Visual Pairing Products */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
              {/* Product A */}
              <div style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
                <span className="badge badge-neutral" style={{ marginBottom: '6px', fontSize: '10px' }}>{rule.product_a.category}</span>
                <div style={{ fontSize: '12px', fontWeight: 500, color: 'var(--text-primary)', lineClamp: 2 }}>{rule.product_a.title}</div>
                <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 600 }} className="font-mono">${rule.product_a.price}</div>
              </div>

              {/* Plus Icon */}
              <div style={{
                width: '24px',
                height: '24px',
                borderRadius: '50%',
                backgroundColor: 'var(--bg-surface-raised)',
                border: '1px solid var(--border-default)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0
              }}>
                <Plus size={13} color="var(--text-tertiary)" />
              </div>

              {/* Product B */}
              <div style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
                <span className="badge badge-neutral" style={{ marginBottom: '6px', fontSize: '10px' }}>{rule.product_b.category}</span>
                <div style={{ fontSize: '12px', fontWeight: 500, color: 'var(--text-primary)', lineClamp: 2 }}>{rule.product_b.title}</div>
                <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 600 }} className="font-mono">${rule.product_b.price}</div>
              </div>
            </div>

            {/* Bundle Box */}
            <div style={{
              padding: '10px 12px',
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'var(--bg-app)',
              border: '1px solid var(--border-subtle)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <div>
                <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>Suggested Bundle Price</div>
                <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-primary)' }} className="font-mono">
                  ${rule.recommended_bundle.suggested_discount_price}{' '}
                  <span style={{ fontSize: '11px', textDecoration: 'line-through', color: 'var(--text-disabled)' }}>
                    ${rule.recommended_bundle.bundle_price}
                  </span>
                </div>
              </div>

              <span className="badge badge-warning" style={{ fontSize: '10px' }}>
                Save ${rule.recommended_bundle.bundle_savings}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
