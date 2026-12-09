import React from 'react';
import { 
  LayoutDashboard, 
  TrendingUp, 
  Users, 
  Boxes, 
  ShoppingBag, 
  Bell, 
  Layers
} from 'lucide-react';

export default function Sidebar({ activeTab, setActiveTab, alertCount = 2 }) {
  const navGroups = [
    {
      group: "Analytics & ML",
      items: [
        { id: 'overview', label: 'Executive Overview', icon: LayoutDashboard, badge: null },
        { id: 'forecast', label: 'Demand Forecasting', icon: TrendingUp, badge: 'ML' },
      ]
    },
    {
      group: "Customer & Inventory",
      items: [
        { id: 'customers', label: 'Customer RFM & Churn', icon: Users, badge: null },
        { id: 'inventory', label: 'Inventory Health Risk', icon: Boxes, badge: 'Risk' },
        { id: 'recommendations', label: 'Market Basket Rules', icon: ShoppingBag, badge: 'Apriori' },
      ]
    },
    {
      group: "System Monitoring",
      items: [
        { id: 'alerts-center', label: 'Anomaly & Alerts', icon: Bell, badge: alertCount ? `${alertCount}` : null },
      ]
    }
  ];

  return (
    <aside style={{
      width: '240px',
      backgroundColor: 'var(--bg-surface)',
      borderRight: '1px solid var(--border-subtle)',
      display: 'flex',
      flexDirection: 'column',
      flexShrink: 0,
      height: '100vh',
      position: 'sticky',
      top: 0,
      overflowY: 'auto'
    }}>
      {/* Workspace / Product Header */}
      <div style={{
        padding: '16px 18px',
        borderBottom: '1px solid var(--border-subtle)',
        display: 'flex',
        alignItems: 'center',
        gap: '10px'
      }}>
        <div style={{
          width: '28px',
          height: '28px',
          borderRadius: 'var(--radius-md)',
          backgroundColor: 'var(--accent-primary)',
          color: '#FFFFFF',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontWeight: 700,
          fontSize: '13px'
        }}>
          <Layers size={16} />
        </div>
        <div>
          <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-primary)', letterSpacing: '-0.01em', lineHeight: 1.2 }}>
            Commerce Analytics
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>Production Workspace</div>
        </div>
      </div>

      {/* Nav List */}
      <nav style={{ padding: '14px 10px', flex: 1, display: 'flex', flexDirection: 'column', gap: '18px' }}>
        {navGroups.map((group, gIdx) => (
          <div key={gIdx} style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
            <div style={{ 
              fontSize: '11px', 
              fontWeight: 600, 
              color: 'var(--text-tertiary)', 
              textTransform: 'uppercase', 
              letterSpacing: '0.06em', 
              padding: '4px 10px 6px' 
            }}>
              {group.group}
            </div>

            {group.items.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    width: '100%',
                    padding: '7px 10px',
                    borderRadius: 'var(--radius-md)',
                    border: '1px solid transparent',
                    backgroundColor: isActive ? 'var(--bg-surface-active)' : 'transparent',
                    borderColor: isActive ? 'var(--border-default)' : 'transparent',
                    color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                    fontWeight: isActive ? 600 : 400,
                    fontSize: '13px',
                    cursor: 'pointer',
                    transition: 'all 0.1s ease',
                    textAlign: 'left'
                  }}
                  onMouseEnter={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.backgroundColor = 'var(--bg-surface-raised)';
                      e.currentTarget.style.color = 'var(--text-primary)';
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.backgroundColor = 'transparent';
                      e.currentTarget.style.color = 'var(--text-secondary)';
                    }
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '9px' }}>
                    <Icon size={15} color={isActive ? 'var(--accent-primary)' : 'var(--text-tertiary)'} />
                    <span>{item.label}</span>
                  </div>

                  {item.badge && (
                    <span className={`badge ${
                      item.badge === 'Risk' ? 'badge-danger' :
                      item.badge === 'ML' ? 'badge-info' :
                      item.badge === 'Apriori' ? 'badge-neutral' : 'badge-neutral'
                    }`} style={{ fontSize: '10px', padding: '1px 5px' }}>
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        ))}
      </nav>

      {/* Engine Status Footer */}
      <div style={{
        padding: '12px 16px',
        borderTop: '1px solid var(--border-subtle)',
        backgroundColor: 'var(--bg-subtle)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div className="status-indicator" />
          <span style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>API Connected</span>
        </div>
        <div style={{ fontSize: '11px', color: 'var(--text-tertiary)', fontFamily: 'var(--font-mono)' }}>FastAPI:8000</div>
      </div>
    </aside>
  );
}
