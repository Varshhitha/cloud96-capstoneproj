import React, { useEffect, useState } from 'react';
import { Entity, HealthStatus } from './types/catalogue';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { MetricsBar } from './components/MetricsBar';
import { CatalogueTable } from './components/CatalogueTable';
import { EntityModal } from './components/EntityModal';
import { Search, SlidersHorizontal, AlertTriangle, Layers, ShieldCheck, Database, RefreshCw } from 'lucide-react';

export function App() {
  const [entities, setEntities] = useState<Entity[]>([]);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [selectedEntity, setSelectedEntity] = useState<Entity | null>(null);
  const [filterState, setFilterState] = useState<string>('ALL');
  const [filterTier, setFilterTier] = useState<string>('ALL');
  const [search, setSearch] = useState<string>('');
  const [role, setRole] = useState<'viewer' | 'operator' | 'admin'>('operator');
  const [activeTab, setActiveTab] = useState<string>('catalogue');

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
        fetch(url).then(r => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/health`).then(r => (r.ok ? r.json() : null)),
      ]);
      setEntities(resEntities);
      setHealth(resHealth);
    } catch (e) {
      console.error('API fetch error:', e);
    }
  };

  const triggerIngest = async () => {
    try {
      await fetch(`${API_BASE}/ingest?day_index=179`, { method: 'POST' });
      fetchData();
    } catch (e) {
      alert('Ingest error: ' + e);
    }
  };

  const injectFault = async (faultType: string) => {
    try {
      await fetch(`${API_BASE}/admin/inject-fault?fault_type=${faultType}`, { method: 'POST' });
      fetchData();
    } catch (e) {
      alert('Fault error: ' + e);
    }
  };

  // Filter tab synchronization
  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    if (tab === 'ghosts') {
      setFilterState('STALE');
    } else if (tab === 'ownership') {
      setFilterState('ORPHANED');
    } else if (tab === 'catalogue') {
      setFilterState('ALL');
    }
  };

  // Client-side tier filtering on top of fetched entities
  const displayedEntities = entities.filter((e) => {
    if (filterTier !== 'ALL' && e.tier !== filterTier) return false;
    return true;
  });

  return (
    <div className="flex min-h-screen bg-slate-900 text-slate-100 font-sans selection:bg-brand-500 selection:text-white">
      {/* Enterprise Left Sidebar */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={handleTabChange}
        health={health}
        role={role}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
        {/* Top Navbar */}
        <Header
          health={health}
          role={role}
          setRole={setRole}
          onTriggerIngest={triggerIngest}
          onInjectFault={injectFault}
        />

        {/* Dashboard Main Container */}
        <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6">
          {/* Degraded Operational Mode Alert Banner */}
          {health?.status === 'degraded' && (
            <div className="bg-amber-950/60 border border-amber-500/40 text-amber-200 px-4 py-3.5 rounded-xl shadow-lg flex items-start gap-3.5 animate-in slide-in-from-top-2 duration-300">
              <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
              <div className="text-xs leading-relaxed">
                <strong className="font-bold text-amber-300 block mb-0.5 text-sm">
                  DEGRADED OPERATIONAL MODE: {health.mode}
                </strong>
                The corporate directory client tripped its 3-strike circuit breaker after consecutive upstream timeouts.
                The system has gracefully fallen back to in-memory TTL cached owner records and safe UNKNOWN status fallbacks.
                Catalogue queries and ghost telemetry triangulation remain 100% available with zero downtime.
              </div>
            </div>
          )}

          {/* Metrics Overview Cards */}
          <MetricsBar health={health} />

          {/* Search, Filter & Actions Toolbar */}
          <div className="bg-slate-850 border border-slate-750 p-4 rounded-xl shadow-sm space-y-3">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
              {/* Search Bar */}
              <div className="relative flex-1 max-w-md">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder="Search service name, ID, or team..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full bg-slate-900 text-slate-200 placeholder-slate-500 pl-9 pr-3 py-2 text-xs rounded-lg border border-slate-700 focus:outline-none focus:ring-2 focus:ring-brand-500 transition-all"
                />
              </div>

              {/* Filter Controls */}
              <div className="flex flex-wrap items-center gap-2.5">
                {/* Staleness Filter Dropdown */}
                <div className="relative">
                  <select
                    value={filterState}
                    onChange={(e) => setFilterState(e.target.value)}
                    className="bg-slate-900 text-slate-200 border border-slate-700 rounded-lg px-3 py-2 text-xs font-medium focus:outline-none focus:ring-2 focus:ring-brand-500 cursor-pointer pr-8"
                  >
                    <option value="ALL">All Staleness States</option>
                    <option value="ACTIVE">Active Only</option>
                    <option value="STALE">Stale / Ghost Only</option>
                    <option value="ORPHANED">Orphaned Owners Only</option>
                    <option value="UNKNOWN">Unknown State Only</option>
                  </select>
                </div>

                {/* Tier Filter Dropdown */}
                <div className="relative">
                  <select
                    value={filterTier}
                    onChange={(e) => setFilterTier(e.target.value)}
                    className="bg-slate-900 text-slate-200 border border-slate-700 rounded-lg px-3 py-2 text-xs font-medium focus:outline-none focus:ring-2 focus:ring-brand-500 cursor-pointer pr-8"
                  >
                    <option value="ALL">All Tiers</option>
                    <option value="TIER-1">Tier 1 (Mission-Critical)</option>
                    <option value="TIER-2">Tier 2 (Core Business)</option>
                    <option value="TIER-3">Tier 3 (Supporting)</option>
                  </select>
                </div>

                {/* Clear Filters Button */}
                {(filterState !== 'ALL' || filterTier !== 'ALL' || search) && (
                  <button
                    onClick={() => {
                      setFilterState('ALL');
                      setFilterTier('ALL');
                      setSearch('');
                    }}
                    className="text-xs text-brand-400 hover:text-brand-300 font-semibold px-2 py-1"
                  >
                    Reset
                  </button>
                )}
              </div>
            </div>

            {/* Results count banner */}
            <div className="flex items-center justify-between text-[11px] text-slate-400 border-t border-slate-800 pt-2.5">
              <span>
                Showing <strong className="text-slate-200 font-mono">{displayedEntities.length}</strong> of{' '}
                <strong className="text-slate-200 font-mono">{health?.entities_count || 60}</strong> registered microservices
              </span>
              <span className="flex items-center gap-1.5 font-mono">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block"></span>
                <span>Provenance: Live GitOps & Runtime Signals</span>
              </span>
            </div>
          </div>

          {/* Service Catalogue Data Table */}
          <CatalogueTable entities={displayedEntities} onSelect={(e) => setSelectedEntity(e)} />

          {/* Enterprise Footer */}
          <footer className="pt-6 pb-2 border-t border-slate-800 text-center text-xs text-slate-500 flex flex-col sm:flex-row items-center justify-between gap-3">
            <div>
              <strong>Continuum Developer Portal</strong> · Reference: Spotify Backstage Component Model
            </div>
            <div className="flex items-center gap-4 text-[11px]">
              <span>O2 Derivation: Active</span>
              <span>•</span>
              <span>O3 Ghost Triangulator: Active</span>
              <span>•</span>
              <span>O4 Ownership Checker: Active</span>
            </div>
          </footer>
        </main>

        {/* Entity Details Modal / Drawer */}
        {selectedEntity && (
          <EntityModal entity={selectedEntity} onClose={() => setSelectedEntity(null)} />
        )}
      </div>
    </div>
  );
}

export default App;
