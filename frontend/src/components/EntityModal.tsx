import React from 'react';
import { X, Server, Activity, UserCheck, ShieldCheck, CheckCircle2, AlertTriangle, ExternalLink } from 'lucide-react';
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
    <div className="fixed inset-0 z-50 bg-[#0F172A]/40 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-white border border-[#E5E7EB] rounded-xl max-w-2xl w-full shadow-modal overflow-hidden my-8 animate-in fade-in duration-150 text-[#202938]">
        {/* Header */}
        <div className="px-6 py-4 border-b border-[#E5E7EB] bg-[#F7F8FA] flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base font-semibold text-[#202938]">
                Entity Details: {entity.id}
              </h2>
              <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-white text-[#344054] border border-[#D0D5DD]">
                {entity.tier}
              </span>
            </div>
            <p className="text-xs text-[#667085] mt-0.5">{entity.name}</p>
          </div>

          <button
            onClick={onClose}
            className="w-7 h-7 rounded-md bg-white border border-[#D0D5DD] hover:bg-[#F2F4F7] text-[#667085] hover:text-[#202938] flex items-center justify-center transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-5 max-h-[72vh] overflow-y-auto text-xs">
          {/* Metadata Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
              <span className="text-[10px] uppercase font-semibold text-[#667085] block">Staleness State</span>
              <span className="font-semibold text-[#202938] mt-0.5 inline-flex items-center gap-1.5">
                <span
                  className={`w-1.5 h-1.5 rounded-full ${
                    isActive ? 'bg-[#12B76A]' : isGhost ? 'bg-[#F04438]' : 'bg-[#F79009]'
                  }`}
                />
                {entity.staleness_state}
              </span>
            </div>

            <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
              <span className="text-[10px] uppercase font-semibold text-[#667085] block">Confidence</span>
              <span className="font-semibold text-[#202938] font-mono mt-0.5 block">
                {(entity.confidence * 100).toFixed(0)}%
              </span>
            </div>

            <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
              <span className="text-[10px] uppercase font-semibold text-[#667085] block">Team</span>
              <span className="font-semibold text-[#202938] capitalize mt-0.5 block">
                {entity.team}
              </span>
            </div>

            <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
              <span className="text-[10px] uppercase font-semibold text-[#667085] block">Lifecycle</span>
              <span className="font-semibold text-[#202938] capitalize mt-0.5 block">
                {entity.lifecycle || 'production'}
              </span>
            </div>
          </div>

          {/* Section: Ownership Information */}
          <div className="border border-[#E5E7EB] rounded-lg p-4 bg-white">
            <h3 className="font-semibold text-xs text-[#202938] uppercase tracking-wider mb-2.5 text-[#475467]">
              Ownership & Directory Status
            </h3>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-2.5 bg-[#F7F8FA] rounded-md border border-[#E5E7EB]">
              <div>
                <div className="text-[11px] text-[#667085]">Assigned Owner</div>
                <div className="font-medium text-[#202938]">{entity.owner_ref}</div>
              </div>
              <div>
                <span
                  className={`text-[11px] font-semibold px-2 py-0.5 rounded border ${
                    entity.owner_status === 'VALID'
                      ? 'bg-[#ECFDF3] text-[#027A48] border-[#A6F4C5]'
                      : 'bg-[#FEF3F2] text-[#B42318] border-[#FECDCA]'
                  }`}
                >
                  Status: {entity.owner_status}
                </span>
              </div>
            </div>

            {/* Recommended Successor Callout */}
            {entity.suggested_successor && (
              <div className="mt-3 bg-[#ECFDF3] border border-[#A6F4C5] p-3 rounded-md">
                <div className="font-semibold text-[#027A48] flex items-center gap-1.5">
                  <ShieldCheck className="w-4 h-4" />
                  <span>Recommended Successor: {entity.suggested_successor}</span>
                </div>
                <div className="text-[#344054] text-[11px] mt-1">
                  {entity.successor_reason || 'Identified via dominant Git commit activity and team hierarchy.'}
                </div>
                <button
                  id="fix-owner-btn"
                  onClick={() => {
                    alert(`Owner successfully reassigned to ${entity.suggested_successor}!`);
                  }}
                  className="mt-2.5 bg-[#027A48] hover:bg-[#05603A] text-white text-xs font-semibold px-3 py-1.5 rounded-md transition-colors shadow-sm"
                >
                  Fix Owner: Reassign to Successor
                </button>
              </div>
            )}
          </div>

          {/* Section: Runtime Telemetry */}
          <div className="border border-[#E5E7EB] rounded-lg p-4 bg-white">
            <h3 className="font-semibold text-xs text-[#202938] uppercase tracking-wider mb-2.5 text-[#475467]">
              Runtime Telemetry Signals
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 mb-3">
              <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
                <div className="text-[10px] uppercase font-semibold text-[#667085]">Pod Information</div>
                <div className={`text-sm font-semibold font-mono mt-0.5 ${isGhost ? 'text-[#B42318]' : 'text-[#027A48]'}`}>
                  {isGhost ? '0 Replicas' : '2 / 2 Running'}
                </div>
                <div className="text-[10px] text-[#667085] mt-0.5">
                  {isGhost ? 'Pods de-provisioned' : 'Healthy containers'}
                </div>
              </div>

              <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
                <div className="text-[10px] uppercase font-semibold text-[#667085]">Ingress Traffic</div>
                <div className={`text-sm font-semibold font-mono mt-0.5 ${isGhost ? 'text-[#B42318]' : 'text-[#027A48]'}`}>
                  {isGhost ? '0.0 req/s' : '24.8 req/s'}
                </div>
                <div className="text-[10px] text-[#667085] mt-0.5">
                  {isGhost ? 'Drained ingress traffic' : 'Active incoming traffic'}
                </div>
              </div>

              <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
                <div className="text-[10px] uppercase font-semibold text-[#667085]">Health Probe History</div>
                <div className={`text-sm font-semibold font-mono mt-0.5 ${isGhost ? 'text-[#B42318]' : 'text-[#027A48]'}`}>
                  {isGhost ? 'Failing (Dead)' : 'Passing (200 OK)'}
                </div>
                <div className="text-[10px] text-[#667085] mt-0.5">
                  Hysteresis window active
                </div>
              </div>
            </div>

            {/* Diagnostic Evidence / Reasons */}
            <div className="p-2.5 bg-[#F7F8FA] border border-[#E5E7EB] rounded-md">
              <strong className="text-[#344054] block mb-1">Signal Reasons:</strong>
              <ul className="list-disc list-inside space-y-0.5 text-[#475467] text-[11px]">
                {entity.evidence_summary?.stale_reasons && entity.evidence_summary.stale_reasons.length > 0 ? (
                  entity.evidence_summary.stale_reasons.map((r, i) => (
                    <li key={i} className="text-[#B42318]">{r}</li>
                  ))
                ) : (
                  <li className="text-[#027A48]">No staleness triggers logged — service is active and healthy.</li>
                )}
              </ul>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="px-6 py-3 border-t border-[#E5E7EB] bg-[#F7F8FA] flex justify-end">
          <button
            onClick={onClose}
            className="bg-white hover:bg-[#F2F4F7] text-[#344054] border border-[#D0D5DD] px-4 py-1.5 rounded-md text-xs font-medium transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
