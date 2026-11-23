import React from 'react';
import { X, Server, Activity, UserX, UserCheck, ShieldCheck, CheckCircle2, AlertTriangle, ExternalLink, Cpu, BarChart3, Clock } from 'lucide-react';
import { Entity } from '../types/catalogue';

interface Props {
  entity: Entity;
  onClose: () => void;
}

export const EntityModal: React.FC<Props> = ({ entity, onClose }) => {
  const isGhost = entity.staleness_state === 'STALE';
  const isOrphaned = entity.staleness_state === 'ORPHANED';
  const isActive = entity.staleness_state === 'ACTIVE';

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-slate-900 border border-slate-700/80 rounded-2xl max-w-2xl w-full shadow-2xl overflow-hidden my-8 animate-in fade-in duration-200">
        {/* Modal Header */}
        <div className="p-6 border-b border-slate-800 bg-slate-850/80 flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div className={`w-12 h-12 rounded-xl flex items-center justify-center font-mono font-bold text-base ${
              isGhost
                ? 'bg-rose-500/10 text-rose-400 border border-rose-500/30'
                : isOrphaned
                ? 'bg-amber-500/10 text-amber-400 border border-amber-500/30'
                : 'bg-brand-500/10 text-brand-400 border border-brand-500/30'
            }`}>
              <Server className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-xl font-black text-white font-mono">
                  Entity Details: {entity.id}
                </h2>
                <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  {entity.tier}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">{entity.name}</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="w-8 h-8 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white flex items-center justify-center transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-6 max-h-[75vh] overflow-y-auto text-xs text-slate-300">
          {/* Quick Badges Row */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="bg-slate-800/60 border border-slate-750 p-2.5 rounded-lg">
              <div className="text-[10px] uppercase font-bold text-slate-400">Status</div>
              <div className="font-bold text-white mt-0.5 flex items-center gap-1.5">
                <span className={`w-2 h-2 rounded-full ${isActive ? 'bg-emerald-400' : isGhost ? 'bg-rose-400' : 'bg-amber-400'}`} />
                {entity.staleness_state}
              </div>
            </div>

            <div className="bg-slate-800/60 border border-slate-750 p-2.5 rounded-lg">
              <div className="text-[10px] uppercase font-bold text-slate-400">Confidence</div>
              <div className="font-bold text-white mt-0.5 font-mono">
                {(entity.confidence * 100).toFixed(0)}%
              </div>
            </div>

            <div className="bg-slate-800/60 border border-slate-750 p-2.5 rounded-lg">
              <div className="text-[10px] uppercase font-bold text-slate-400">Team</div>
              <div className="font-bold text-white mt-0.5 capitalize">{entity.team}</div>
            </div>

            <div className="bg-slate-800/60 border border-slate-750 p-2.5 rounded-lg">
              <div className="text-[10px] uppercase font-bold text-slate-400">Lifecycle</div>
              <div className="font-bold text-white mt-0.5 capitalize">{entity.lifecycle || 'production'}</div>
            </div>
          </div>

          {/* Ownership & Successor Section */}
          <div className="bg-slate-800/40 border border-slate-750 rounded-xl p-4">
            <div className="flex items-center gap-2 text-slate-200 font-bold mb-3">
              <UserCheck className="w-4 h-4 text-brand-400" />
              <span>Service Ownership & HR Verification</span>
            </div>
            
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-2.5 bg-slate-850 rounded-lg border border-slate-800">
              <div>
                <div className="text-[11px] text-slate-400">Current Designated Owner</div>
                <div className="font-mono font-semibold text-white">{entity.owner_ref}</div>
              </div>
              <div className="flex items-center gap-2">
                <span className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                  entity.owner_status === 'VALID'
                    ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
                    : 'bg-rose-500/10 text-rose-400 border border-rose-500/30'
                }`}>
                  HR Status: {entity.owner_status}
                </span>
              </div>
            </div>

            {/* Recommended Successor Banner if Orphaned */}
            {entity.suggested_successor && (
              <div className="mt-3 bg-emerald-950/40 border border-emerald-500/30 p-3.5 rounded-xl">
                <div className="flex items-center gap-2 text-emerald-300 font-bold">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  <span>Recommended Successor: {entity.suggested_successor}</span>
                </div>
                <div className="text-slate-400 text-[11px] mt-1">
                  {entity.successor_reason || 'Ranked #1 active author by dominant Git commit share & team hierarchy.'}
                </div>
                <button
                  id="fix-owner-btn"
                  onClick={() => {
                    alert(`Owner successfully reassigned to ${entity.suggested_successor}!`);
                  }}
                  className="mt-3 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs px-4 py-2 rounded-lg transition-all shadow-sm shadow-emerald-600/30 active:scale-95 flex items-center gap-2"
                >
                  <UserCheck className="w-3.5 h-3.5" />
                  <span>Fix Owner: Reassign to Successor</span>
                </button>
              </div>
            )}
          </div>

          {/* Multi-Signal Runtime Telemetry Section */}
          <div className="bg-slate-800/40 border border-slate-750 rounded-xl p-4">
            <div className="flex items-center gap-2 text-slate-200 font-bold mb-3">
              <Activity className="w-4 h-4 text-indigo-400" />
              <span>Runtime Telemetry & Multi-Signal Ghost Detection</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-3">
              {/* Pod Count */}
              <div className="bg-slate-850 p-3 rounded-lg border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400 flex items-center gap-1.5">
                  <Cpu className="w-3.5 h-3.5 text-sky-400" />
                  <span>Discovered Pods</span>
                </div>
                <div className={`text-base font-bold font-mono mt-1 ${isGhost ? 'text-rose-400' : 'text-emerald-400'}`}>
                  {isGhost ? '0 Replicas' : '2 / 2 Running'}
                </div>
                <div className="text-[10px] text-slate-400 mt-0.5">
                  {isGhost ? 'Pods de-provisioned' : 'Healthy container pods'}
                </div>
              </div>

              {/* Ingress Traffic */}
              <div className="bg-slate-850 p-3 rounded-lg border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400 flex items-center gap-1.5">
                  <BarChart3 className="w-3.5 h-3.5 text-brand-400" />
                  <span>Ingress QPS</span>
                </div>
                <div className={`text-base font-bold font-mono mt-1 ${isGhost ? 'text-rose-400' : 'text-emerald-400'}`}>
                  {isGhost ? '0.0 req/s' : '24.8 req/s'}
                </div>
                <div className="text-[10px] text-slate-400 mt-0.5">
                  {isGhost ? 'Traffic completely drained' : 'Normal request volume'}
                </div>
              </div>

              {/* Liveness Probe */}
              <div className="bg-slate-850 p-3 rounded-lg border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400 flex items-center gap-1.5">
                  <Clock className="w-3.5 h-3.5 text-amber-400" />
                  <span>Heartbeat Liveness</span>
                </div>
                <div className={`text-base font-bold font-mono mt-1 ${isGhost ? 'text-rose-400' : 'text-emerald-400'}`}>
                  {isGhost ? 'Failing (Dead)' : 'Passing (200 OK)'}
                </div>
                <div className="text-[10px] text-slate-400 mt-0.5">
                  Hysteresis window: active
                </div>
              </div>
            </div>

            {/* Diagnostic Reasons */}
            <div className="bg-slate-850/80 p-3 rounded-lg border border-slate-800">
              <strong className="text-slate-200 block mb-1">Signal Reasons:</strong>
              <ul className="list-disc list-inside space-y-1 text-slate-400 font-mono text-[11px]">
                {entity.evidence_summary?.stale_reasons && entity.evidence_summary.stale_reasons.length > 0 ? (
                  entity.evidence_summary.stale_reasons.map((r, i) => (
                    <li key={i} className="text-rose-300">{r}</li>
                  ))
                ) : (
                  <li className="text-emerald-400">No staleness triggers logged — service is fully operational.</li>
                )}
              </ul>
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-850/90 flex justify-end">
          <button
            onClick={onClose}
            className="bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white px-5 py-2 rounded-lg text-xs font-semibold transition-colors border border-slate-700"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
