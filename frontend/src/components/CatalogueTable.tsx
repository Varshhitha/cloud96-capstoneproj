import React from 'react';
import { Entity } from '../types/catalogue';

interface Props {
  entities: Entity[];
  onSelect: (entity: Entity) => void;
}

export const CatalogueTable: React.FC<Props> = ({ entities, onSelect }) => {
  return (
    <div style={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px', overflow: 'hidden' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '14px' }}>
        <thead>
          <tr style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0', color: '#475569' }}>
            <th style={{ padding: '12px 16px' }}>SERVICE ID / NAME</th>
            <th style={{ padding: '12px 16px' }}>TIER</th>
            <th style={{ padding: '12px 16px' }}>TEAM</th>
            <th style={{ padding: '12px 16px' }}>PRIMARY OWNER</th>
            <th style={{ padding: '12px 16px' }}>STALENESS STATE</th>
            <th style={{ padding: '12px 16px' }}>CONFIDENCE</th>
            <th style={{ padding: '12px 16px' }}>ACTION</th>
          </tr>
        </thead>
        <tbody>
          {entities.map(e => (
            <tr key={e.id} style={{ borderBottom: '1px solid #f1f5f9' }}>
              <td style={{ padding: '12px 16px' }}>
                <strong>{e.id}</strong>
                <div style={{ color: '#64748b', fontSize: '12px' }}>{e.name}</div>
              </td>
              <td style={{ padding: '12px 16px' }}>
                <span style={{ fontSize: '12px', background: '#e2e8f0', padding: '2px 8px', borderRadius: '4px' }}>{e.tier}</span>
              </td>
              <td style={{ padding: '12px 16px' }}>{e.team}</td>
              <td style={{ padding: '12px 16px' }}>
                <div>{e.owner_ref}</div>
                {e.owner_status === 'DEPARTED' && (
                  <span style={{ color: '#b91c1c', fontSize: '11px', fontWeight: 'bold' }}>⚠️ OWNER DEPARTED</span>
                )}
                {e.owner_status === 'TRANSFERRED' && (
                  <span style={{ color: '#d97706', fontSize: '11px', fontWeight: 'bold' }}>🔄 TRANSFERRED</span>
                )}
              </td>
              <td style={{ padding: '12px 16px' }}>
                <span style={{
                  padding: '4px 8px',
                  borderRadius: '4px',
                  fontSize: '12px',
                  fontWeight: 'bold',
                  background: e.staleness_state === 'ACTIVE' ? '#dcfce7' : (e.staleness_state === 'STALE' ? '#fee2e2' : '#fef3c7'),
                  color: e.staleness_state === 'ACTIVE' ? '#166534' : (e.staleness_state === 'STALE' ? '#991b1b' : '#92400e'),
                }}>
                  {e.staleness_state}
                </span>
              </td>
              <td style={{ padding: '12px 16px' }}>{(e.confidence * 100).toFixed(0)}%</td>
              <td style={{ padding: '12px 16px' }}>
                <button onClick={() => onSelect(e)} style={{ background: '#f1f5f9', border: '1px solid #cbd5e1', padding: '4px 8px', borderRadius: '4px', cursor: 'pointer', fontSize: '12px' }}>
                  Inspect
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
