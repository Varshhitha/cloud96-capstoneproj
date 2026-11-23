import React from 'react';
import { HealthStatus } from '../types/catalogue';

interface Props {
  health: HealthStatus | null;
}

export const MetricsBar: React.FC<Props> = ({ health }) => {
  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' }}>
      <div style={{ background: '#ffffff', border: '1px solid #e2e8f0', padding: '16px', borderRadius: '8px' }}>
        <div style={{ fontSize: '12px', color: '#64748b' }}>TOTAL ENTITIES</div>
        <div style={{ fontSize: '24px', fontWeight: 'bold' }}>{health?.entities_count || 0}</div>
      </div>
      <div style={{ background: '#ffffff', border: '1px solid #e2e8f0', padding: '16px', borderRadius: '8px' }}>
        <div style={{ fontSize: '12px', color: '#166534' }}>ACTIVE (HEALTHY)</div>
        <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#166534' }}>{health?.staleness_breakdown?.ACTIVE || 0}</div>
      </div>
      <div style={{ background: '#ffffff', border: '1px solid #e2e8f0', padding: '16px', borderRadius: '8px' }}>
        <div style={{ fontSize: '12px', color: '#b91c1c' }}>STALE / GHOSTS</div>
        <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#b91c1c' }}>{health?.staleness_breakdown?.STALE || 0}</div>
      </div>
      <div style={{ background: '#ffffff', border: '1px solid #e2e8f0', padding: '16px', borderRadius: '8px' }}>
        <div style={{ fontSize: '12px', color: '#d97706' }}>ORPHANED (DEPARTED)</div>
        <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#d97706' }}>{health?.staleness_breakdown?.ORPHANED || 0}</div>
      </div>
    </div>
  );
};
