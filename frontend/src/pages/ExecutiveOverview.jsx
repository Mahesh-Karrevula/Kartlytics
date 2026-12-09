import React, { useEffect, useState } from 'react';
import { 
  DollarSign, 
  ShoppingBag, 
  TrendingUp, 
  Users, 
  Layers,
  ArrowRight,
  RefreshCw
} from 'lucide-react';
import { 
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  BarChart, Bar
} from 'recharts';
import KpiCard from '../components/KpiCard';
import { 
  fetchExecutiveKPIs, 
  fetchSalesTrend, 
  fetchCategoryPerformance, 
  fetchTopSelling,
  fetchTrafficAttribution 
} from '../api';

export default function ExecutiveOverview({ onNavigate, dataSource = 'all', refreshNonce = 0 }) {
  const [kpis, setKpis] = useState(null);
  const [salesTrend, setSalesTrend] = useState([]);
  const [trendInterval, setTrendInterval] = useState('monthly');
  const [categories, setCategories] = useState([]);
  const [topProducts, setTopProducts] = useState([]);
  const [traffic, setTraffic] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      setLoading(true);
      const [kpiRes, trendRes, catRes, topRes, trafficRes] = await Promise.all([
        fetchExecutiveKPIs(dataSource),
        fetchSalesTrend(trendInterval, dataSource),
        fetchCategoryPerformance(dataSource),
        fetchTopSelling(5, dataSource),
        fetchTrafficAttribution(dataSource)
      ]);
      setKpis(kpiRes);
      setSalesTrend(trendRes.trend || []);
      setCategories(catRes.categories || []);
      setTopProducts(topRes.top_products || []);
      setTraffic(trafficRes.traffic_sources || []);
    } catch (err) {
      console.error('Error loading executive overview data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [trendInterval, dataSource, refreshNonce]);

  if (loading && !kpis) {
    return (
      <div style={{ padding: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-secondary)', gap: '10px' }}>
        <RefreshCw size={16} className="animate-spin" color="var(--accent-primary)" />
        <span style={{ fontSize: '13px' }}>Loading executive analytics...</span>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Top Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Executive Overview</h1>
          <p className="page-subtitle">
            Consolidated operational performance across order transactions, margins, customer equity, and marketing channels.
          </p>
        </div>

        <div className="segmented-group">
          {['daily', 'weekly', 'monthly'].map((iv) => (
            <button
              key={iv}
              onClick={() => setTrendInterval(iv)}
              className={`segmented-item ${trendInterval === iv ? 'active' : ''}`}
              style={{ textTransform: 'capitalize' }}
            >
              {iv}
            </button>
          ))}
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid-cards">
        <KpiCard
          title="Gross Revenue"
          value={Math.round(kpis?.total_revenue || 0)}
          prefix="$"
          trend={kpis?.period_30d?.revenue_mom_growth_pct}
          trendLabel="30d MoM"
          icon={DollarSign}
        />
        <KpiCard
          title="Net Operating Profit"
          value={Math.round(kpis?.total_profit || 0)}
          prefix="$"
          suffix={` (${kpis?.profit_margin_pct || 0}%)`}
          icon={TrendingUp}
        />
        <KpiCard
          title="Total Orders"
          value={kpis?.total_orders || 0}
          trend={kpis?.period_30d?.orders_mom_growth_pct}
          trendLabel="30d MoM"
          icon={ShoppingBag}
        />
        <KpiCard
          title="Average Order Value"
          value={kpis?.average_order_value || 0}
          prefix="$"
          icon={Layers}
        />
        <KpiCard
          title="Active Customers"
          value={kpis?.active_customers || 0}
          icon={Users}
        />
      </div>

      {/* Primary Analytics Section: Revenue Trend & Category Breakdown */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '16px' }}>
        {/* Sales Trend Chart */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="section-title">Revenue & Net Profit</div>
              <div className="section-subtitle">Historical trajectory aggregated by {trendInterval} periods</div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', fontSize: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '2px', backgroundColor: 'var(--accent-primary)' }} />
                <span style={{ color: 'var(--text-secondary)' }}>Revenue</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '2px', backgroundColor: 'var(--status-success-text)' }} />
                <span style={{ color: 'var(--text-secondary)' }}>Profit</span>
              </div>
            </div>
          </div>

          <div className="card-body">
            <div style={{ height: '280px', width: '100%' }}>
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={salesTrend} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" vertical={false} />
                  <XAxis dataKey="period" stroke="var(--text-tertiary)" fontSize={11} tickLine={false} />
                  <YAxis stroke="var(--text-tertiary)" fontSize={11} tickLine={false} tickFormatter={(v) => `$${(v/1000).toFixed(0)}k`} />
                  <Tooltip
                    contentStyle={{ 
                      backgroundColor: 'var(--bg-surface-raised)', 
                      borderColor: 'var(--border-default)', 
                      borderRadius: '6px',
                      color: 'var(--text-primary)',
                      fontSize: '12px',
                      boxShadow: '0 4px 12px rgba(0,0,0,0.3)'
                    }}
                    itemStyle={{ color: 'var(--text-primary)' }}
                    formatter={(value, name) => [`$${Number(value).toLocaleString()}`, name]}
                  />
                  <Area type="monotone" dataKey="revenue" name="Revenue" stroke="var(--accent-primary)" strokeWidth={1.5} fillOpacity={0.12} fill="var(--accent-primary)" />
                  <Area type="monotone" dataKey="profit" name="Profit" stroke="var(--status-success-text)" strokeWidth={1.5} fillOpacity={0.12} fill="var(--status-success-text)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Category Share */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column' }}>
          <div className="card-header">
            <div>
              <div className="section-title">Category Revenue Share</div>
              <div className="section-subtitle">Performance by product vertical</div>
            </div>
          </div>

          <div className="card-body" style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '14px', overflowY: 'auto' }}>
            {categories.slice(0, 6).map((c) => (
              <div key={c.category_id} style={{ display: 'flex', flexDirection: 'column', gap: '5px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
                  <span style={{ fontWeight: 500, color: 'var(--text-primary)' }}>{c.name}</span>
                  <span style={{ color: 'var(--text-secondary)' }} className="font-mono">${Math.round(c.revenue).toLocaleString()} ({c.revenue_share_pct}%)</span>
                </div>
                {/* Clean progress track */}
                <div style={{ width: '100%', height: '4px', backgroundColor: 'var(--bg-surface-raised)', borderRadius: '2px', overflow: 'hidden' }}>
                  <div style={{
                    width: `${c.revenue_share_pct}%`,
                    height: '100%',
                    backgroundColor: 'var(--accent-primary)',
                    borderRadius: '2px'
                  }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Secondary Section: Top Products Table & Channel Attribution */}
      <div style={{ display: 'grid', gridTemplateColumns: '1.3fr 0.7fr', gap: '16px' }}>
        {/* Top Performing Products */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="section-title">Top Performing SKUs</div>
              <div className="section-subtitle">Highest grossing inventory items</div>
            </div>
            <button 
              onClick={() => onNavigate && onNavigate('inventory')}
              className="btn-ghost" 
              style={{ fontSize: '12px', padding: '4px 8px' }}
            >
              <span>Inventory Risk</span>
              <ArrowRight size={12} />
            </button>
          </div>

          <div className="card-body" style={{ padding: 0 }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Category</th>
                  <th style={{ textAlign: 'right' }}>Units Sold</th>
                  <th style={{ textAlign: 'right' }}>Revenue</th>
                </tr>
              </thead>
              <tbody>
                {topProducts.map((p) => (
                  <tr key={p.product_id}>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <div>
                          <div style={{ fontWeight: 500, color: 'var(--text-primary)', fontSize: '13px' }}>{p.title}</div>
                          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }} className="font-mono">{p.sku}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className="badge badge-neutral">{p.category_name}</span>
                    </td>
                    <td style={{ textAlign: 'right' }} className="font-mono">
                      {p.units_sold.toLocaleString()}
                    </td>
                    <td style={{ textAlign: 'right', fontWeight: 600 }} className="font-mono">
                      ${Math.round(p.total_revenue).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Marketing Attribution */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="section-title">Payment Attribution</div>
              <div className="section-subtitle">Revenue by payment method ({dataSource})</div>
            </div>
          </div>

          <div className="card-body">
            <div style={{ height: '220px' }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={traffic} layout="vertical" margin={{ left: 10, right: 10, top: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" horizontal={false} />
                  <XAxis type="number" stroke="var(--text-tertiary)" fontSize={10} tickLine={false} tickFormatter={(v) => `$${(v/1000).toFixed(0)}k`} />
                  <YAxis dataKey="source" type="category" stroke="var(--text-secondary)" fontSize={11} tickLine={false} width={85} />
                  <Tooltip
                    contentStyle={{ backgroundColor: 'var(--bg-surface-raised)', borderColor: 'var(--border-default)', borderRadius: '6px', fontSize: '12px' }}
                    formatter={(value) => [`$${Number(value).toLocaleString()}`, 'Revenue']}
                  />
                  <Bar dataKey="revenue" fill="var(--accent-primary)" radius={[0, 3, 3, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
