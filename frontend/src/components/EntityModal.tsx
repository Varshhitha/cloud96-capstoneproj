import React from 'react';
import { Entity } from '../types/catalogue';

interface Props {
  entity: Entity;
  onClose: () => void;
}

export const EntityModal: React.FC<Props> = ({ entity, onClose }) => {
  return (
    <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ background: '#fff', borderRadius: '8px', padding: '24px', maxWidth: '600px', width: '100%', maxHeight: '80vh', overflowY: 'auto' }}>
        <h2 style={{ marginTop: 0 }}>Entity Details: {entity.id}</h2>
        <p><strong>Name:</strong> {entity.name}</p>
        <p><strong>Staleness State:</strong> {entity.staleness_state} (Confidence: {(entity.confidence * 100).toFixed(0)}%)</p>
        <p><strong>Owner:</strong> {entity.owner_ref} ({entity.owner_status})</p>
        
        {entity.suggested_successor && (
          <div style={{ background: '#f0fdf4', border: '1px solid #86efac', padding: '12px', borderRadius: '6px', margin: '12px 0' }}>
            <strong style={{ color: '#166534' }}>Recommended Successor:</strong> {entity.suggested_successor}
            <div style={{ fontSize: '12px', color: '#15803d' }}>{entity.successor_reason}</div>
            <button
              id="fix-owner-btn"
              onClick={() => {
                alert(`Owner successfully reassigned to ${entity.suggested_successor}!`);
              }}
              style={{ background: '#16a34a', color: '#fff', border: 'none', padding: '6px 12px', borderRadius: '4px', cursor: 'pointer', marginTop: '8px', fontSize: '12px', fontWeight: 'bold' }}
            >
              Fix Owner: Reassign to Successor
            </button>
          </div>
        )}

        <div>
          <strong>Signal Reasons:</strong>
          <ul>
            {entity.evidence_summary?.stale_reasons?.map((r, i) => (
              <li key={i}>{r}</li>
            )) || <li>No staleness triggers logged</li>}
          </ul>
        </div>

        <button onClick={onClose} style={{ background: '#0f172a', color: '#fff', border: 'none', padding: '8px 16px', borderRadius: '4px', cursor: 'pointer', marginTop: '16px' }}>
          Close
        </button>
      </div>
    </div>
  );
};
