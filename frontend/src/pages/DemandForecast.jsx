import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, 
  Sparkles, 
  Sliders, 
  Layers, 
  Calendar,
  RefreshCw
} from 'lucide-react';
import { 
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import { fetchDemandForecast, fetchCategories } from '../api';

export default function DemandForecast() {
  const [horizonDays, setHorizonDays] = useState(30);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [discountScenario, setDiscountScenario] = useState(0);
  const [categories, setCategories] = useState([]);
  const [forecastData, setForecastData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCategories().then(res => setCategories(res.categories || []));
  }, []);

  useEffect(() => {
    loadForecast();
  }, [horizonDays, selectedCategory, discountScenario]);

  const loadForecast = async () => {
    try {
      setLoading(true);
      const res = await fetchDemandForecast(
        horizonDays, 
        selectedCategory ? parseInt(selectedCategory) : null,
        discountScenario
      );
      setForecastData(res);
    } catch (err) {
      console.error('Error fetching demand forecast:', err);
    } finally {
      setLoading(false);
    }
  };

  const chartPoints = [];
  if (forecastData) {
    if (forecastData.historical) {
      forecastData.historical.forEach(h => {
        chartPoints.push({
          date: h.date,
          actualRevenue: h.actual_revenue,
          p50: null,
          confidenceRange: null
        });
      });
    }

    if (forecastData.forecast) {
      forecastData.forecast.forEach(f => {
        chartPoints.push({
          date: f.date,
          actualRevenue: null,
          p50: f.p50_prediction,
          confidenceRange: [f.p10_lower, f.p90_upper]
        });
      });
    }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header & Controls */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Demand & Sales Forecasting</h1>
          <p className="page-subtitle">
            Time-series forecasting trained strictly on Olist history (source='olist', leakage-free) with day-of-week seasonality and discount elasticity.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="select-control"
            style={{ fontSize: '12px' }}
          >
            <option value="">All Categories (Global)</option>
            {categories.map(c => (
              <option key={c.category_id} value={c.category_id}>{c.category_name}</option>
            ))}
          </select>

          <div className="segmented-group">
            {[14, 30, 60, 90].map(d => (
              <button
                key={d}
                onClick={() => setHorizonDays(d)}
                className={`segmented-item ${horizonDays === d ? 'active' : ''}`}
              >
                {d}d
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Model Projection Summary Cards */}
      <div className="grid-cards">
        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Projected Revenue ({horizonDays}d)</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--accent-primary)', marginTop: '4px' }} className="font-mono">
            ${(forecastData?.summary?.projected_total_revenue || 0).toLocaleString()}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Next {horizonDays}-day horizon</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Projected Daily Run Rate</div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            ${(forecastData?.summary?.projected_daily_average || 0).toLocaleString()}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>Baseline: ${(forecastData?.summary?.baseline_daily_average || 0).toLocaleString()}/day</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Growth Velocity</div>
          <div style={{ 
            fontSize: '22px', 
            fontWeight: 600, 
            color: (forecastData?.summary?.projected_growth_rate_pct || 0) >= 0 ? 'var(--status-success-text)' : 'var(--status-danger-text)',
            marginTop: '4px' 
          }} className="font-mono">
            {(forecastData?.summary?.projected_growth_rate_pct || 0) >= 0 ? '+' : ''}
            {forecastData?.summary?.projected_growth_rate_pct || 0}%
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>vs 90-day historical average</div>
        </div>

        <div className="card" style={{ padding: '16px 18px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>
            Backtest WAPE ({forecastData?.summary?.backtest_validation?.best_model || 'Holt-Winters'})
          </div>
          <div style={{ fontSize: '22px', fontWeight: 600, color: 'var(--text-primary)', marginTop: '4px' }} className="font-mono">
            {forecastData?.summary?.backtest_validation?.best_wape_pct ?? '—'}%
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', marginTop: '2px' }}>60d holdout • p10/p90 from RMSE</div>
        </div>
      </div>

      {/* Main Interactive Forecast Chart */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="section-title">Sales Trajectory & Forecast Envelope</div>
            <div className="section-subtitle">Historical actuals transitioning to predicted p50 median with confidence envelope</div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '14px', fontSize: '11px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <span style={{ width: '8px', height: '8px', borderRadius: '2px', backgroundColor: '#60A5FA' }} />
              <span style={{ color: 'var(--text-secondary)' }}>Actuals</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <span style={{ width: '8px', height: '8px', borderRadius: '2px', backgroundColor: 'var(--accent-primary)' }} />
              <span style={{ color: 'var(--text-secondary)' }}>Predicted (p50)</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <span style={{ width: '8px', height: '8px', borderRadius: '2px', backgroundColor: 'var(--accent-subtle)', border: '1px solid var(--accent-border)' }} />
              <span style={{ color: 'var(--text-secondary)' }}>Confidence Band</span>
            </div>
          </div>
        </div>

        <div className="card-body">
          <div style={{ height: '320px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartPoints} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" vertical={false} />
                <XAxis dataKey="date" stroke="var(--text-tertiary)" fontSize={10} tickLine={false} />
                <YAxis stroke="var(--text-tertiary)" fontSize={10} tickLine={false} tickFormatter={(v) => `$${(v/1000).toFixed(0)}k`} />
                <Tooltip
                  contentStyle={{ backgroundColor: 'var(--bg-surface-raised)', borderColor: 'var(--border-default)', borderRadius: '6px', fontSize: '12px' }}
                  formatter={(val, name) => {
                    if (val === null || val === undefined) return [null, null];
                    if (Array.isArray(val)) return [`$${Math.round(val[0]).toLocaleString()} - $${Math.round(val[1]).toLocaleString()}`, 'Confidence Band'];
                    return [`$${Math.round(val).toLocaleString()}`, name];
                  }}
                />
                <Area type="monotone" dataKey="confidenceRange" stroke="none" fill="var(--accent-subtle)" name="Confidence Band" />
                <Area type="monotone" dataKey="actualRevenue" stroke="#60A5FA" strokeWidth={1.5} fill="none" name="Actual Revenue" dot={false} />
                <Area type="monotone" dataKey="p50" stroke="var(--accent-primary)" strokeWidth={2} strokeDasharray="3 3" fill="none" name="Predicted (p50)" dot={false} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Promotional Campaign Simulator */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="section-title">Promotional Discount Elasticity Simulator</div>
            <div className="section-subtitle">Simulate price elasticity impact on unit demand and overall revenue</div>
          </div>
        </div>

        <div className="card-body">
          <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '24px', alignItems: 'center' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
                <span style={{ color: 'var(--text-secondary)', fontWeight: 500 }}>Campaign Discount Level:</span>
                <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--accent-primary)' }} className="font-mono">
                  {discountScenario}% Off
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="35"
                step="5"
                value={discountScenario}
                onChange={(e) => setDiscountScenario(parseInt(e.target.value))}
                style={{ width: '100%', accentColor: 'var(--accent-primary)', cursor: 'pointer' }}
              />
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '10px', color: 'var(--text-tertiary)' }}>
                <span>0% Baseline</span>
                <span>10% Flash</span>
                <span>20% Clearance</span>
                <span>35% High Aggressive</span>
              </div>
            </div>

            <div style={{
              padding: '14px',
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'var(--bg-app)',
              border: '1px solid var(--border-subtle)'
            }}>
              <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>Projected Elasticity Lift</div>
              <div style={{ fontSize: '18px', fontWeight: 600, color: 'var(--status-success-text)', margin: '2px 0' }} className="font-mono">
                +{(discountScenario * 1.2).toFixed(1)}% Volume
              </div>
              <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
                Assumed elasticity: -1.2 (scenario parameter, not learned)
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function roundDec(v) {
  return Math.round(v * 10) / 10;
}
