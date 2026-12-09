import React from 'react';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';

export default function KpiCard({ title, value, prefix = '', suffix = '', trend, trendLabel, icon: Icon }) {
  const isPositive = trend >= 0;
  
  return (
    <div className="card" style={{ padding: '16px 18px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
        <span style={{ fontSize: '12px', fontWeight: 500, color: 'var(--text-secondary)' }}>
          {title}
        </span>
        {Icon && (
          <Icon size={16} color="var(--text-tertiary)" />
        )}
      </div>

      <div style={{ display: 'flex', alignItems: 'baseline', gap: '3px', marginBottom: '6px' }}>
        <span style={{ 
          fontSize: '22px', 
          fontWeight: 600, 
          color: 'var(--text-primary)', 
          letterSpacing: '-0.025em',
          fontFamily: 'var(--font-sans)',
          fontFeatureSettings: 'tnum'
        }}>
          {prefix}{typeof value === 'number' ? value.toLocaleString() : value}{suffix}
        </span>
      </div>

      {trend !== undefined && (
        <div style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '11px' }}>
          <span style={{
            display: 'inline-flex',
            alignItems: 'center',
            fontWeight: 600,
            color: isPositive ? 'var(--status-success-text)' : 'var(--status-danger-text)'
          }}>
            {isPositive ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}
            {Math.abs(trend)}%
          </span>
          <span style={{ color: 'var(--text-tertiary)' }}>{trendLabel || 'vs prior period'}</span>
        </div>
      )}
    </div>
  );
}
