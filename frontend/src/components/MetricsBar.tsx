import React from 'react';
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
    <div className="bg-white border border-[#E5E7EB] rounded-lg shadow-subtle mb-6 grid grid-cols-2 lg:grid-cols-5 divide-y lg:divide-y-0 lg:divide-x divide-[#E5E7EB]">
      {/* Total Entities */}
      <div className="p-4">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-[#667085]">
          TOTAL ENTITIES
        </div>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className="text-2xl font-semibold text-[#202938] font-mono">{total}</span>
          <span className="text-xs text-[#98A2B3]">services</span>
        </div>
        <div className="mt-1 text-[11px] text-[#667085]">100% derived from infra</div>
      </div>

      {/* Active Healthy */}
      <div className="p-4">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-[#027A48]">
          ACTIVE (HEALTHY)
        </div>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className="text-2xl font-semibold text-[#027A48] font-mono">{active}</span>
          <span className="text-xs text-[#027A48]/70">
            {total > 0 ? `(${Math.round((active / total) * 100)}%)` : ''}
          </span>
        </div>
        <div className="mt-1 text-[11px] text-[#667085]">Live heartbeat verified</div>
      </div>

      {/* Stale / Ghosts */}
      <div className="p-4">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-[#B42318]">
          STALE / GHOSTS
        </div>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className="text-2xl font-semibold text-[#B42318] font-mono">{stale}</span>
          <span className="text-xs text-[#B42318]/70">decommissioned</span>
        </div>
        <div className="mt-1 text-[11px] text-[#667085]">Triangulated: pods=0, qps=0</div>
      </div>

      {/* Orphaned Owners */}
      <div className="p-4">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-[#B54708]">
          ORPHANED (DEPARTED)
        </div>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className="text-2xl font-semibold text-[#B54708] font-mono">{orphaned}</span>
          <span className="text-xs text-[#B54708]/70">need successor</span>
        </div>
        <div className="mt-1 text-[11px] text-[#667085]">Departed HR directory owners</div>
      </div>

      {/* Resilience / Circuit Breaker State */}
      <div className="p-4 col-span-2 lg:col-span-1">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-[#3569B8]">
          CIRCUIT BREAKER
        </div>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className="text-xl font-semibold text-[#202938]">
            {isHealthy ? 'Normal' : 'Tripped'}
          </span>
          <span
            className={`w-2 h-2 rounded-full ${
              isHealthy ? 'bg-[#12B76A]' : 'bg-[#F79009]'
            }`}
          />
        </div>
        <div className="mt-1 text-[11px] text-[#667085]">
          {isHealthy ? 'Gateway connected' : 'Degraded mode fallback'}
        </div>
      </div>
    </div>
  );
};
