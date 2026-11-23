import React from 'react';
import { Layers, Activity, UserX, ShieldCheck, Database, FileCode, ExternalLink } from 'lucide-react';
import { HealthStatus } from '../types/catalogue';

interface Props {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  health: HealthStatus | null;
  role: 'viewer' | 'operator' | 'admin';
}

export const Sidebar: React.FC<Props> = ({ activeTab, setActiveTab, health, role }) => {
  const staleCount = health?.staleness_breakdown?.STALE || 0;
  const orphanCount = health?.staleness_breakdown?.ORPHANED || 0;

  return (
    <aside className="w-64 bg-slate-950 border-r border-slate-800 flex flex-col shrink-0 min-h-screen text-slate-300 select-none">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800/80 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 via-brand-500 to-indigo-500 flex items-center justify-center text-white shadow-lg shadow-brand-500/20 ring-1 ring-white/20">
            <Layers className="w-5 h-5" />
          </div>
          <div>
            <div className="font-bold text-white text-base tracking-tight flex items-center gap-1.5">
              Continuum
              <span className="text-[10px] font-semibold bg-brand-500/10 text-brand-400 border border-brand-500/20 px-1.5 py-0.5 rounded">v2.0</span>
            </div>
            <div className="text-xs text-slate-400 font-medium">Developer Portal</div>
          </div>
        </div>
      </div>

      {/* Navigation Sections */}
      <div className="flex-1 py-4 px-3 space-y-6 overflow-y-auto">
        <div>
          <div className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Catalogue & Services
          </div>
          <nav className="space-y-1">
            <button
              onClick={() => setActiveTab('catalogue')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'catalogue'
                  ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30 font-semibold'
                  : 'text-slate-300 hover:text-white hover:bg-slate-900/80'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Layers className="w-4 h-4" />
                <span>Service Catalogue</span>
              </div>
              <span className={`text-xs px-2 py-0.5 rounded-full font-mono ${
                activeTab === 'catalogue' ? 'bg-brand-700 text-brand-100' : 'bg-slate-800 text-slate-400'
              }`}>
                {health?.entities_count || 60}
              </span>
            </button>

            <button
              onClick={() => setActiveTab('ghosts')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'ghosts'
                  ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30 font-semibold'
                  : 'text-slate-300 hover:text-white hover:bg-slate-900/80'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Activity className="w-4 h-4 text-rose-400" />
                <span>Ghost Detector</span>
              </div>
              {staleCount > 0 && (
                <span className="text-xs px-1.5 py-0.5 rounded-full bg-rose-500/20 text-rose-300 font-mono font-semibold border border-rose-500/30">
                  {staleCount}
                </span>
              )}
            </button>

            <button
              onClick={() => setActiveTab('ownership')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'ownership'
                  ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30 font-semibold'
                  : 'text-slate-300 hover:text-white hover:bg-slate-900/80'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <UserX className="w-4 h-4 text-amber-400" />
                <span>Orphaned Owners</span>
              </div>
              {orphanCount > 0 && (
                <span className="text-xs px-1.5 py-0.5 rounded-full bg-amber-500/20 text-amber-300 font-mono font-semibold border border-amber-500/30">
                  {orphanCount}
                </span>
              )}
            </button>
          </nav>
        </div>

        <div>
          <div className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Resilience & Operations
          </div>
          <nav className="space-y-1">
            <button
              onClick={() => setActiveTab('resilience')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'resilience'
                  ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30 font-semibold'
                  : 'text-slate-300 hover:text-white hover:bg-slate-900/80'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>Circuit Breaker</span>
              </div>
              <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded uppercase ${
                health?.status === 'healthy' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-amber-500/10 text-amber-400'
              }`}>
                {health?.status === 'healthy' ? 'Normal' : 'Tripped'}
              </span>
            </button>

            <button
              onClick={() => setActiveTab('telemetry')}
              className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'telemetry'
                  ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30 font-semibold'
                  : 'text-slate-300 hover:text-white hover:bg-slate-900/80'
              }`}
            >
              <Database className="w-4 h-4 text-indigo-400" />
              <span>Multi-Signal Telemetry</span>
            </button>
          </nav>
        </div>

        <div>
          <div className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Documentation & Spec
          </div>
          <div className="space-y-1">
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noreferrer"
              className="flex items-center justify-between px-3 py-2 rounded-lg text-sm text-slate-300 hover:text-white hover:bg-slate-900/80 transition-colors"
            >
              <div className="flex items-center gap-2.5">
                <FileCode className="w-4 h-4 text-sky-400" />
                <span>OpenAPI / Swagger</span>
              </div>
              <ExternalLink className="w-3.5 h-3.5 text-slate-500" />
            </a>
          </div>
        </div>
      </div>

      {/* User Session & Role Card */}
      <div className="p-4 border-t border-slate-800/80 bg-slate-950/60">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center font-bold text-xs text-brand-400">
            {role[0].toUpperCase()}
          </div>
          <div className="flex-1 min-w-0">
            <div className="text-xs font-semibold text-white capitalize truncate">{role} Session</div>
            <div className="text-[11px] text-slate-400 flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block"></span>
              <span>Cluster: Production</span>
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
};
