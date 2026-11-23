import React from 'react';
import { ChevronRight } from 'lucide-react';
import { Entity } from '../types/catalogue';

interface Props {
  entities: Entity[];
  onSelect: (entity: Entity) => void;
}

export const CatalogueTable: React.FC<Props> = ({ entities, onSelect }) => {
  if (entities.length === 0) {
    return (
      <div className="bg-white border border-[#E5E7EB] rounded-lg p-12 text-center shadow-subtle">
        <h3 className="text-sm font-semibold text-[#202938]">No matching services</h3>
        <p className="text-xs text-[#667085] mt-1 max-w-sm mx-auto">
          No services match the active search query or filter selection. Try adjusting the filters.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white border border-[#E5E7EB] rounded-lg overflow-hidden shadow-subtle">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="bg-[#F7F8FA] border-b border-[#E5E7EB] text-[#667085] font-semibold uppercase tracking-wider text-[11px]">
              <th className="py-3 px-4">SERVICE ID / NAME</th>
              <th className="py-3 px-3">TIER</th>
              <th className="py-3 px-3">TEAM</th>
              <th className="py-3 px-4">PRIMARY OWNER</th>
              <th className="py-3 px-3">STALENESS STATE</th>
              <th className="py-3 px-3">CONFIDENCE</th>
              <th className="py-3 px-4 text-right">ACTION</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#F2F4F7]">
            {entities.map((e) => {
              const isGhost = e.staleness_state === 'STALE';
              const isOrphaned = e.staleness_state === 'ORPHANED';
              const isActive = e.staleness_state === 'ACTIVE';

              return (
                <tr
                  key={e.id}
                  onClick={() => onSelect(e)}
                  className="hover:bg-[#F9FAFB] transition-colors cursor-pointer group"
                >
                  {/* Service ID / Name */}
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2">
                      <div>
                        <div className="font-mono font-semibold text-[#202938] group-hover:text-[#3569B8] transition-colors flex items-center gap-1.5">
                          <strong>{e.id}</strong>
                          <span className="text-[10px] text-[#667085] font-sans font-normal border border-[#E5E7EB] px-1 py-0.2 rounded bg-[#F7F8FA]">
                            {e.kind || 'service'}
                          </span>
                        </div>
                        <div className="text-[#667085] text-[11px] truncate max-w-xs">{e.name}</div>
                      </div>
                    </div>
                  </td>

                  {/* Tier */}
                  <td className="py-3 px-3">
                    <span
                      className={`inline-block px-2 py-0.5 rounded text-[11px] font-mono font-medium border ${
                        e.tier === 'TIER-1'
                          ? 'bg-[#EEF4FF] text-[#3538CD] border-[#C7D7FE]'
                          : e.tier === 'TIER-2'
                          ? 'bg-[#F0F9FF] text-[#026AA2] border-[#B9E6FE]'
                          : 'bg-[#F2F4F7] text-[#344054] border-[#EAECF0]'
                      }`}
                    >
                      {e.tier}
                    </span>
                  </td>

                  {/* Team */}
                  <td className="py-3 px-3">
                    <span className="text-[#344054] font-medium capitalize bg-[#F7F8FA] px-2 py-0.5 rounded border border-[#E5E7EB]">
                      {e.team}
                    </span>
                  </td>

                  {/* Primary Owner */}
                  <td className="py-3 px-4">
                    <div className="text-[#344054] font-medium truncate max-w-[200px]">
                      {e.owner_ref}
                    </div>
                    {e.owner_status === 'DEPARTED' && (
                      <span className="inline-block mt-0.5 text-[10px] font-semibold text-[#B42318] bg-[#FEF3F2] border border-[#FECDCA] px-1.5 py-0.2 rounded">
                        ⚠️ OWNER DEPARTED
                      </span>
                    )}
                    {e.owner_status === 'TRANSFERRED' && (
                      <span className="inline-block mt-0.5 text-[10px] font-semibold text-[#B54708] bg-[#FFFAEB] border border-[#FEDF89] px-1.5 py-0.2 rounded">
                        🔄 TRANSFERRED
                      </span>
                    )}
                    {e.owner_status === 'VALID' && (
                      <span className="text-[10px] text-[#027A48] font-medium">
                        Active in directory
                      </span>
                    )}
                  </td>

                  {/* Staleness State */}
                  <td className="py-3 px-3">
                    <span
                      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${
                        isActive
                          ? 'bg-[#ECFDF3] text-[#027A48] border-[#A6F4C5]'
                          : isGhost
                          ? 'bg-[#FEF3F2] text-[#B42318] border-[#FECDCA]'
                          : isOrphaned
                          ? 'bg-[#FFFAEB] text-[#B54708] border-[#FEDF89]'
                          : 'bg-[#F2F4F7] text-[#475467] border-[#EAECF0]'
                      }`}
                    >
                      <span
                        className={`w-1.5 h-1.5 rounded-full ${
                          isActive
                            ? 'bg-[#12B76A]'
                            : isGhost
                            ? 'bg-[#F04438]'
                            : isOrphaned
                            ? 'bg-[#F79009]'
                            : 'bg-[#98A2B3]'
                        }`}
                      />
                      {e.staleness_state}
                    </span>
                  </td>

                  {/* Confidence */}
                  <td className="py-3 px-3">
                    <div className="flex items-center gap-2">
                      <div className="w-12 bg-[#EAECF0] rounded-full h-1.5 overflow-hidden">
                        <div
                          className={`h-full rounded-full ${
                            isActive
                              ? 'bg-[#12B76A]'
                              : isGhost
                              ? 'bg-[#F04438]'
                              : 'bg-[#F79009]'
                          }`}
                          style={{ width: `${e.confidence * 100}%` }}
                        />
                      </div>
                      <span className="font-mono text-[#344054] font-medium">
                        {(e.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                  </td>

                  {/* Action */}
                  <td className="py-3 px-4 text-right">
                    <button
                      onClick={(ev) => {
                        ev.stopPropagation();
                        onSelect(e);
                      }}
                      className="inline-flex items-center gap-1 bg-white hover:bg-[#F9FAFB] text-[#344054] border border-[#D0D5DD] px-2.5 py-1 rounded-md text-xs font-medium transition-colors shadow-subtle hover:border-[#98A2B3]"
                    >
                      <span>Inspect</span>
                      <ChevronRight className="w-3.5 h-3.5 text-[#98A2B3]" />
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
