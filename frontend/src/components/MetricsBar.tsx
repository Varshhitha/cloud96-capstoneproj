import React from 'react';
import { Layers, CheckCircle2, AlertOctagon, UserX, ShieldCheck } from 'lucide-react';
import { HealthStatus } from '../types/catalogue';

interface Props {
  health: HealthStatus | null;
}

export const MetricsBar: React.FC<Props> = ({ health }) => {
  const total = health?.entities_count || 0;
  const active = health?.staleness_breakdown?.ACTIVE || 0;
  const stale = health?.staleness_breakdown?.STALE || 0;
  const orphaned = health?.staleness_breakdown?.ORPHANED || 0;
  const isHealthy = health?.status === 'healthy';

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      {/* Total Entities Card */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-slate-600 transition-all">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-bold uppercase tracking-wider text-slate-400">TOTAL ENTITIES</span>
          <div className="w-8 h-8 rounded-lg bg-brand-500/10 text-brand-400 flex items-center justify-center">
            <Layers className="w-4 h-4" />
          </div>
        </div>
        <div className="flex items-baseline gap-2">
          <div className="text-3xl font-black text-white font-mono">{total}</div>
          <span className="text-xs text-slate-400">catalogued</span>
        </div>
        <div className="mt-2 text-[11px] text-slate-400 flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-brand-400"></span>
          <span>100% derived from Git & K8s</span>
        </div>
      </div>

      {/* Active Healthy Card */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-emerald-500/40 transition-all">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">ACTIVE (HEALTHY)</span>
          <div className="w-8 h-8 rounded-lg bg-emerald-500/10 text-emerald-400 flex items-center justify-center">
            <CheckCircle2 className="w-4 h-4" />
          </div>
        </div>
        <div className="flex items-baseline gap-2">
          <div className="text-3xl font-black text-emerald-400 font-mono">{active}</div>
          <span className="text-xs text-emerald-400/80">
            {total > 0 ? `${Math.round((active / total) * 100)}%` : '0%'}
          </span>
        </div>
        <div className="mt-2 text-[11px] text-slate-400 flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
          <span>Active pods & ingress traffic verified</span>
        </div>
      </div>

      {/* Stale / Ghosts Card */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-rose-500/40 transition-all">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-bold uppercase tracking-wider text-rose-400">STALE / GHOSTS</span>
          <div className="w-8 h-8 rounded-lg bg-rose-500/10 text-rose-400 flex items-center justify-center">
            <AlertOctagon className="w-4 h-4" />
          </div>
        </div>
        <div className="flex items-baseline gap-2">
          <div className="text-3xl font-black text-rose-400 font-mono">{stale}</div>
          <span className="text-xs text-rose-400/80">decommissioned</span>
        </div>
        <div className="mt-2 text-[11px] text-slate-400 flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-rose-400"></span>
          <span>Triangulated: pods=0 & QPS=0</span>
        </div>
      </div>

      {/* Orphaned Owners Card */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl p-4 shadow-sm hover:border-amber-500/40 transition-all">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-bold uppercase tracking-wider text-amber-400">ORPHANED (DEPARTED)</span>
          <div className="w-8 h-8 rounded-lg bg-amber-500/10 text-amber-400 flex items-center justify-center">
            <UserX className="w-4 h-4" />
          </div>
        </div>
        <div className="flex items-baseline gap-2">
          <div className="text-3xl font-black text-amber-400 font-mono">{orphaned}</div>
          <span className="text-xs text-amber-400/80">need reassignment</span>
        </div>
        <div className="mt-2 text-[11px] text-slate-400 flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
          <span>Successors automatically ranked</span>
        </div>
      </div>
    </div>
  );
};
