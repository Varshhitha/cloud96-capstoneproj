import React from 'react';
import { RefreshCw, AlertTriangle, ShieldCheck, CheckCircle2, Zap } from 'lucide-react';
import { HealthStatus } from '../types/catalogue';

interface Props {
  health: HealthStatus | null;
  role: 'viewer' | 'operator' | 'admin';
  setRole: (role: 'viewer' | 'operator' | 'admin') => void;
  onTriggerIngest: () => void;
  onInjectFault: (faultType: string) => void;
}

export const Header: React.FC<Props> = ({
  health,
  role,
  setRole,
  onTriggerIngest,
  onInjectFault,
}) => {
  const isHealthy = health?.status === 'healthy';

  return (
    <header className="border-b border-slate-800 bg-slate-900/90 backdrop-blur-md sticky top-0 z-30 px-6 py-4">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        {/* Title and Breadcrumb */}
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-semibold uppercase tracking-wider text-brand-400 font-mono">
              Self-Healing Platform
            </span>
            <span className="text-slate-600">/</span>
            <span className="text-xs text-slate-400 font-medium">Production Registry</span>
          </div>
          <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-3">
            Continuum Developer Portal
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Autonomous Service Catalogue · Drift & Ghost Detection · Reference: Spotify Backstage
          </p>
        </div>

        {/* System Health, Role, and Operations */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Health status badge */}
          <div
            className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-bold border transition-colors ${
              isHealthy
                ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                : 'bg-amber-500/10 text-amber-400 border-amber-500/30 animate-pulse'
            }`}
          >
            <span
              className={`w-2 h-2 rounded-full ${
                isHealthy ? 'bg-emerald-400 shadow-sm shadow-emerald-400' : 'bg-amber-400 shadow-sm shadow-amber-400'
              }`}
            />
            <span>SYSTEM: {health?.status?.toUpperCase() || 'UNKNOWN'}</span>
          </div>

          {/* Role selector */}
          <div className="relative">
            <select
              value={role}
              onChange={(e) => setRole(e.target.value as any)}
              className="bg-slate-800 text-slate-200 border border-slate-700 rounded-lg px-3 py-1.5 text-xs font-medium focus:outline-none focus:ring-2 focus:ring-brand-500 cursor-pointer appearance-none pr-8 hover:bg-slate-750"
            >
              <option value="viewer">Role: Viewer</option>
              <option value="operator">Role: Operator</option>
              <option value="admin">Role: Admin</option>
            </select>
            <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center px-2 text-slate-400">
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
              </svg>
            </div>
          </div>

          {/* Operator Action: Trigger Ingest */}
          {role !== 'viewer' && (
            <button
              onClick={onTriggerIngest}
              className="inline-flex items-center gap-1.5 bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg transition-all shadow-sm shadow-brand-600/30 hover:shadow-brand-500/40 active:scale-95"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Trigger Reconcile Run</span>
            </button>
          )}

          {/* Admin Fault Controls */}
          {role === 'admin' && (
            <div className="flex items-center gap-2 pl-2 border-l border-slate-700/60">
              <button
                onClick={() => onInjectFault('directory_circuit_break')}
                className="inline-flex items-center gap-1.5 bg-amber-600/90 hover:bg-amber-500 text-white text-xs font-medium px-3 py-1.5 rounded-lg transition-all shadow-sm shadow-amber-600/20 active:scale-95"
              >
                <Zap className="w-3.5 h-3.5" />
                <span>Inject Directory Outage</span>
              </button>
              <button
                onClick={() => onInjectFault('recover')}
                className="inline-flex items-center gap-1.5 bg-emerald-600/90 hover:bg-emerald-500 text-white text-xs font-medium px-3 py-1.5 rounded-lg transition-all shadow-sm shadow-emerald-600/20 active:scale-95"
              >
                <ShieldCheck className="w-3.5 h-3.5" />
                <span>Recover All Faults</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
