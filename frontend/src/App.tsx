import React, { useEffect, useState } from 'react';
import { Entity, HealthStatus } from './types/catalogue';
import { MetricsBar } from './components/MetricsBar';
import { CatalogueTable } from './components/CatalogueTable';
import { EntityModal } from './components/EntityModal';

export function App() {
  const [entities, setEntities] = useState<Entity[]>([]);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [selectedEntity, setSelectedEntity] = useState<Entity | null>(null);
  const [filterState, setFilterState] = useState<string>('ALL');
  const [search, setSearch] = useState<string>('');
  const [role, setRole] = useState<'viewer' | 'operator' | 'admin'>('operator');

  const API_BASE = 'http://localhost:8000';

  useEffect(() => {
    fetchData();
  }, [filterState, search]);

  const fetchData = async () => {
    try {
      let url = `${API_BASE}/entities?limit=100`;
      if (filterState !== 'ALL') url += `&state=${filterState}`;
      if (search) url += `&search=${encodeURIComponent(search)}`;
      
      const [resEntities, resHealth] = await Promise.all([
        fetch(url).then(r => r.ok ? r.json() : []),
        fetch(`${API_BASE}/health`).then(r => r.ok ? r.json() : null),
      ]);
      setEntities(resEntities);
      setHealth(resHealth);
    } catch (e) {
      console.error("API fetch error:", e);
    }
  };

  const triggerIngest = async () => {
    try {
      await fetch(`${API_BASE}/ingest?day_index=179`, { method: 'POST' });
      fetchData();
    } catch (e) {
      alert("Ingest error: " + e);
    }
  };

  const injectFault = async (faultType: string) => {
    try {
      await fetch(`${API_BASE}/admin/inject-fault?fault_type=${faultType}`, { method: 'POST' });
      fetchData();
    } catch (e) {
      alert("Fault error: " + e);
    }
  };

  return (
    <div style={{ fontFamily: 'system-ui, sans-serif', padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '2px solid #e2e8f0', paddingBottom: '16px', marginBottom: '24px' }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 'bold', color: '#0f172a' }}>
            CLOUD-96: Self-Healing Developer Portal
          </h1>
          <p style={{ margin: '4px 0 0 0', color: '#64748b', fontSize: '14px' }}>
            Reference: Backstage Software Catalog · Mode: <strong>{health?.mode || 'loading'}</strong>
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <span style={{
            padding: '6px 12px',
            borderRadius: '9999px',
            fontSize: '12px',
            fontWeight: 'bold',
            background: health?.status === 'healthy' ? '#dcfce7' : '#fee2e2',
            color: health?.status === 'healthy' ? '#166534' : '#991b1b',
          }}>
            SYSTEM: {health?.status?.toUpperCase() || 'UNKNOWN'}
          </span>
          <select value={role} onChange={(e) => setRole(e.target.value as any)} style={{ padding: '6px', borderRadius: '4px' }}>
            <option value="viewer">Role: Viewer</option>
            <option value="operator">Role: Operator</option>
            <option value="admin">Role: Admin</option>
          </select>
        </div>
      </header>

      {health?.status === 'degraded' && (
        <div style={{ background: '#fef3c7', borderLeft: '4px solid #f59e0b', padding: '12px 16px', marginBottom: '20px', borderRadius: '4px', color: '#92400e' }}>
          <strong>DEGRADED OPERATIONAL MODE:</strong> {health.mode}. Serving cached verification signals and safe UNKNOWN state.
        </div>
      )}

      <MetricsBar health={health} />

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', gap: '12px' }}>
        <div style={{ display: 'flex', gap: '8px', flex: 1 }}>
          <input
            type="text"
            placeholder="Search service name, ID, or team..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{ padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '6px', width: '280px' }}
          />
          <select value={filterState} onChange={(e) => setFilterState(e.target.value)} style={{ padding: '8px 12px', border: '1px solid #cbd5e1', borderRadius: '6px' }}>
            <option value="ALL">All Staleness States</option>
            <option value="ACTIVE">Active Only</option>
            <option value="STALE">Stale / Ghost Only</option>
            <option value="ORPHANED">Orphaned Owners Only</option>
            <option value="UNKNOWN">Unknown State Only</option>
          </select>
        </div>

        {role !== 'viewer' && (
          <div style={{ display: 'flex', gap: '8px' }}>
            <button onClick={triggerIngest} style={{ background: '#2563eb', color: '#fff', border: 'none', padding: '8px 16px', borderRadius: '6px', cursor: 'pointer', fontWeight: 600 }}>
              Trigger Reconcile Run
            </button>
            {role === 'admin' && (
              <>
                <button onClick={() => injectFault('directory_circuit_break')} style={{ background: '#ea580c', color: '#fff', border: 'none', padding: '8px 12px', borderRadius: '6px', cursor: 'pointer' }}>
                  Inject Directory Outage
                </button>
                <button onClick={() => injectFault('recover')} style={{ background: '#059669', color: '#fff', border: 'none', padding: '8px 12px', borderRadius: '6px', cursor: 'pointer' }}>
                  Recover All Faults
                </button>
              </>
            )}
          </div>
        )}
      </div>

      <CatalogueTable entities={entities} onSelect={(e) => setSelectedEntity(e)} />
      {selectedEntity && <EntityModal entity={selectedEntity} onClose={() => setSelectedEntity(null)} />}
    </div>
  );
}

export default App;
