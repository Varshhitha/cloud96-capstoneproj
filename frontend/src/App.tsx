import React, { useEffect, useState } from 'react';
import { Entity, HealthStatus } from './types/catalogue';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { MetricsBar } from './components/MetricsBar';
import { CatalogueTable } from './components/CatalogueTable';
import { EntityModal } from './components/EntityModal';
import { Search, AlertTriangle } from 'lucide-react';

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
        fetch(url).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/health`).then((r) => (r.ok ? r.json() : null)),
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

  const handleTabChange = (tab: string) => {
    setActiveTab(tab);
    if (tab === 'runtime') {
      setFilterState('STALE');
    } else if (tab === 'ownership') {
      setFilterState('ORPHANED');
    } else if (tab === 'catalogue' || tab === 'overview') {
      setFilterState('ALL');
    }
  };

  const displayedEntities = entities.filter((e) => {
    if (filterTier !== 'ALL' && e.tier !== filterTier) return false;
    return true;
  });

  return (
    <div className="flex min-h-screen bg-[#F7F8FA] text-[#202938] font-sans antialiased">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={handleTabChange}
        health={health}
        role={role}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Navbar */}
        <Header
          health={health}
          role={role}
          setRole={setRole}
          onTriggerIngest={triggerIngest}
          onInjectFault={injectFault}
        />

        {/* Dashboard Main Workspace */}
        <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6">
          {/* Degraded Operational Mode Alert Banner */}
          {health?.status === 'degraded' && (
            <div className="bg-[#FFFAEB] border-l-4 border-[#B54708] p-4 rounded-r-md text-xs text-[#B54708] shadow-subtle">
              <div className="flex items-start gap-2.5">
                <AlertTriangle className="w-4 h-4 text-[#B54708] shrink-0 mt-0.5" />
                <div className="leading-relaxed">
                  <strong className="font-semibold text-sm block mb-0.5">
                    DEGRADED OPERATIONAL MODE: {health.mode}
                  </strong>
                  The directory service client engaged circuit breaker protection following consecutive timeouts.
                  Serving in-memory cached verification states and fallback UNKNOWN statuses. Catalogue queries,
                  derivation, and telemetry triangulation remain 100% available without interruption.
                </div>
              </div>
            </div>
          )}

          {/* Compact Metrics Bar */}
          <MetricsBar health={health} />

          {/* Search, Filter & Actions Toolbar */}
          <div className="bg-white border border-[#E5E7EB] p-3.5 rounded-lg shadow-subtle space-y-2.5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              {/* Search Bar */}
              <div className="relative flex-1 max-w-sm">
                <Search className="w-4 h-4 text-[#98A2B3] absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder="Search service name, ID, or team..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full bg-[#F7F8FA] text-[#202938] placeholder-[#98A2B3] pl-9 pr-3 py-1.5 text-xs rounded-md border border-[#D0D5DD] focus:outline-none focus:ring-1 focus:ring-[#3569B8] focus:border-[#3569B8] transition-colors"
                />
              </div>

              {/* Filter Controls */}
              <div className="flex items-center gap-2">
                {/* Staleness Filter Dropdown */}
                <select
                  value={filterState}
                  onChange={(e) => setFilterState(e.target.value)}
                  className="bg-white text-[#344054] border border-[#D0D5DD] rounded-md px-2.5 py-1.5 text-xs font-medium focus:outline-none focus:ring-1 focus:ring-[#3569B8] focus:border-[#3569B8] cursor-pointer"
                >
                  <option value="ALL">All Staleness States</option>
                  <option value="ACTIVE">Active Only</option>
                  <option value="STALE">Stale / Ghost Only</option>
                  <option value="ORPHANED">Orphaned Owners Only</option>
                  <option value="UNKNOWN">Unknown State Only</option>
                </select>

                {/* Tier Filter Dropdown */}
                <select
                  value={filterTier}
                  onChange={(e) => setFilterTier(e.target.value)}
                  className="bg-white text-[#344054] border border-[#D0D5DD] rounded-md px-2.5 py-1.5 text-xs font-medium focus:outline-none focus:ring-1 focus:ring-[#3569B8] focus:border-[#3569B8] cursor-pointer"
                >
                  <option value="ALL">All Tiers</option>
                  <option value="TIER-1">Tier 1 (Mission-Critical)</option>
                  <option value="TIER-2">Tier 2 (Core Business)</option>
                  <option value="TIER-3">Tier 3 (Supporting)</option>
                </select>

                {/* Reset Filters */}
                {(filterState !== 'ALL' || filterTier !== 'ALL' || search) && (
                  <button
                    onClick={() => {
                      setFilterState('ALL');
                      setFilterTier('ALL');
                      setSearch('');
                    }}
                    className="text-xs text-[#3569B8] hover:text-[#2A5599] font-medium px-2 py-1"
                  >
                    Reset
                  </button>
                )}
              </div>
            </div>

            {/* Results count banner */}
            <div className="flex items-center justify-between text-[11px] text-[#667085] border-t border-[#F2F4F7] pt-2">
              <span>
                Showing <strong className="text-[#202938] font-mono">{displayedEntities.length}</strong> of{' '}
                <strong className="text-[#202938] font-mono">{health?.entities_count || 60}</strong> microservices
              </span>
              <span className="flex items-center gap-1.5 text-[11px]">
                <span className="w-1.5 h-1.5 rounded-full bg-[#12B76A] inline-block"></span>
                <span>Self-Healing Engine Active</span>
              </span>
            </div>
          </div>

          {/* Service Catalogue Data Table */}
          <CatalogueTable entities={displayedEntities} onSelect={(e) => setSelectedEntity(e)} />

          {/* Professional Footer */}
          <footer className="pt-6 pb-4 border-t border-[#E5E7EB] text-center text-xs text-[#667085] flex flex-col sm:flex-row items-center justify-between gap-2">
            <div>
              <strong>Continuum Developer Portal</strong> · Reference: Spotify Backstage Component Model
            </div>
            <div className="flex items-center gap-3 text-[11px] text-[#98A2B3]">
              <span>O2 Derivation Active</span>
              <span>•</span>
              <span>O3 Ghost Detection Active</span>
              <span>•</span>
              <span>O4 Directory Checker Active</span>
            </div>
          </footer>
        </main>

        {/* Entity Details Modal */}
        {selectedEntity && (
          <EntityModal entity={selectedEntity} onClose={() => setSelectedEntity(null)} />
        )}
      </div>
    </div>
  );
}

export default App;
