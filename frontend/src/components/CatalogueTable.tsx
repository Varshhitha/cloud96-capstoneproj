import React from 'react';
import { ExternalLink, ShieldAlert, UserCheck, AlertTriangle, ChevronRight, Server } from 'lucide-react';
import { Entity } from '../types/catalogue';

interface Props {
  entities: Entity[];
  onSelect: (entity: Entity) => void;
}

export const CatalogueTable: React.FC<Props> = ({ entities, onSelect }) => {
  if (entities.length === 0) {
    return (
      <div className="bg-slate-800/60 border border-slate-700/80 rounded-xl p-12 text-center">
        <div className="w-12 h-12 rounded-full bg-slate-700/60 text-slate-400 mx-auto flex items-center justify-center mb-3">
          <Server className="w-6 h-6" />
        </div>
        <h3 className="text-base font-semibold text-white">No services found</h3>
        <p className="text-xs text-slate-400 max-w-sm mx-auto mt-1">
          No services match the current filter or search criteria. Try resetting the filters.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-slate-800/80 border border-slate-700/80 rounded-xl overflow-hidden shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="bg-slate-850/90 border-b border-slate-700/80 text-slate-400 font-bold uppercase tracking-wider">
              <th className="py-3 px-4">SERVICE ID / NAME</th>
              <th className="py-3 px-3">TIER</th>
              <th className="py-3 px-3">TEAM</th>
              <th className="py-3 px-4">PRIMARY OWNER</th>
              <th className="py-3 px-3">STALENESS STATE</th>
              <th className="py-3 px-3">CONFIDENCE</th>
              <th className="py-3 px-3 text-right">ACTION</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700/50">
            {entities.map((e) => {
              const isGhost = e.staleness_state === 'STALE';
              const isOrphaned = e.staleness_state === 'ORPHANED';
              const isActive = e.staleness_state === 'ACTIVE';

              return (
                <tr
                  key={e.id}
                  className="hover:bg-slate-750/70 transition-colors group cursor-pointer"
                  onClick={() => onSelect(e)}
                >
                  {/* Service ID / Name */}
                  <td className="py-3.5 px-4">
                    <div className="flex items-center gap-2.5">
                      <div className={`w-8 h-8 rounded-lg flex items-center justify-center font-mono font-bold text-xs shrink-0 ${
                        isGhost
                          ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                          : isOrphaned
                          ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                          : 'bg-brand-500/10 text-brand-400 border border-brand-500/20'
                      }`}>
                        <Server className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="font-mono font-bold text-white group-hover:text-brand-300 transition-colors flex items-center gap-1.5">
                          <strong>{e.id}</strong>
                          <span className="text-[10px] text-slate-400 font-sans font-normal border border-slate-700 px-1 py-0.2 rounded bg-slate-800">
                            {e.kind || 'service'}
                          </span>
                        </div>
                        <div className="text-slate-400 text-[11px] truncate max-w-xs">{e.name}</div>
                      </div>
                    </div>
                  </td>

                  {/* Tier */}
                  <td className="py-3.5 px-3">
                    <span
                      className={`inline-block px-2 py-0.5 rounded text-[11px] font-mono font-semibold ${
                        e.tier === 'TIER-1'
                          ? 'bg-indigo-500/15 text-indigo-300 border border-indigo-500/30'
                          : e.tier === 'TIER-2'
                          ? 'bg-sky-500/15 text-sky-300 border border-sky-500/30'
                          : 'bg-slate-700/60 text-slate-300 border border-slate-600/40'
                      }`}
                    >
                      {e.tier}
                    </span>
                  </td>

                  {/* Team */}
                  <td className="py-3.5 px-3">
                    <span className="text-slate-300 font-medium capitalize bg-slate-900/60 px-2 py-0.5 rounded border border-slate-750">
                      {e.team}
                    </span>
                  </td>

                  {/* Primary Owner */}
                  <td className="py-3.5 px-4">
                    <div className="text-slate-200 font-medium truncate max-w-[200px]">{e.owner_ref}</div>
                    {e.owner_status === 'DEPARTED' && (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-rose-400 bg-rose-500/10 px-1.5 py-0.5 rounded mt-0.5 border border-rose-500/20">
                        <span>⚠️ OWNER DEPARTED</span>
                      </span>
                    )}
                    {e.owner_status === 'TRANSFERRED' && (
                      <span className="inline-flex items-center gap-1 text-[10px] font-bold text-amber-400 bg-amber-500/10 px-1.5 py-0.5 rounded mt-0.5 border border-amber-500/20">
                        <span>🔄 TRANSFERRED</span>
                      </span>
                    )}
                    {e.owner_status === 'VALID' && (
                      <span className="text-[10px] text-emerald-400 font-medium flex items-center gap-1">
                        <UserCheck className="w-3 h-3" />
                        <span>Active in HR</span>
                      </span>
                    )}
                  </td>

                  {/* Staleness State */}
                  <td className="py-3.5 px-3">
                    <span
                      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold uppercase tracking-wide border ${
                        isActive
                          ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                          : isGhost
                          ? 'bg-rose-500/10 text-rose-400 border-rose-500/30'
                          : isOrphaned
                          ? 'bg-amber-500/10 text-amber-400 border-amber-500/30'
                          : 'bg-slate-700/30 text-slate-400 border-slate-700'
                      }`}
                    >
                      <span
                        className={`w-1.5 h-1.5 rounded-full ${
                          isActive ? 'bg-emerald-400' : isGhost ? 'bg-rose-400' : isOrphaned ? 'bg-amber-400' : 'bg-slate-400'
                        }`}
                      />
                      {e.staleness_state}
                    </span>
                  </td>

                  {/* Confidence */}
                  <td className="py-3.5 px-3">
                    <div className="flex items-center gap-2">
                      <div className="w-12 bg-slate-700/60 rounded-full h-1.5 overflow-hidden">
                        <div
                          className={`h-full rounded-full ${
                            isActive ? 'bg-emerald-400' : isGhost ? 'bg-rose-400' : 'bg-amber-400'
                          }`}
                          style={{ width: `${e.confidence * 100}%` }}
                        />
                      </div>
                      <span className="font-mono text-slate-300 font-semibold">
                        {(e.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                  </td>

                  {/* Action */}
                  <td className="py-3.5 px-3 text-right">
                    <button
                      onClick={(ev) => {
                        ev.stopPropagation();
                        onSelect(e);
                      }}
                      className="inline-flex items-center gap-1 bg-slate-700/60 hover:bg-brand-600 text-slate-200 hover:text-white px-2.5 py-1 rounded-md text-xs font-semibold transition-all border border-slate-600 hover:border-brand-500 shadow-sm"
                    >
                      <span>Inspect</span>
                      <ChevronRight className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
