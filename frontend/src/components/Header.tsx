import React from 'react';
import { RefreshCw, Zap, ShieldCheck } from 'lucide-react';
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
    <header className="h-16 border-b border-[#E5E7EB] bg-white px-6 flex items-center justify-between sticky top-0 z-20">
      {/* Title & Breadcrumb */}
      <div>
        <div className="flex items-center gap-1.5 text-[11px] text-[#667085] mb-0.5">
          <span>Developer Portal</span>
          <span>/</span>
          <span className="text-[#344054] font-medium">Service Catalogue</span>
        </div>
        <h1 className="text-sm font-semibold text-[#202938] tracking-tight">
          Continuum Developer Portal
        </h1>
      </div>

      {/* Status, Role & Actions */}
      <div className="flex items-center gap-3">
        {/* System Health Status Badge */}
        <div
          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border ${
            isHealthy
              ? 'bg-[#ECFDF3] text-[#027A48] border-[#A6F4C5]'
              : 'bg-[#FFFAEB] text-[#B54708] border-[#FEDF89]'
          }`}
        >
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              isHealthy ? 'bg-[#12B76A]' : 'bg-[#F79009]'
            }`}
          />
          <span className="font-semibold">
            SYSTEM: {health?.status?.toUpperCase() || 'UNKNOWN'}
          </span>
        </div>

        {/* User Role Selector */}
        <select
          value={role}
          onChange={(e) => setRole(e.target.value as any)}
          className="bg-white text-[#344054] border border-[#D0D5DD] rounded-md px-2.5 py-1 text-xs font-medium focus:outline-none focus:ring-1 focus:ring-[#3569B8] focus:border-[#3569B8] cursor-pointer"
        >
          <option value="viewer">Role: Viewer</option>
          <option value="operator">Role: Operator</option>
          <option value="admin">Role: Admin</option>
        </select>

        {/* Operator Action: Trigger Ingest */}
        {role !== 'viewer' && (
          <button
            onClick={onTriggerIngest}
            className="inline-flex items-center gap-1.5 bg-[#3569B8] hover:bg-[#2A5599] text-white text-xs font-medium px-3 py-1.5 rounded-md transition-colors shadow-sm"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Trigger Reconcile Run</span>
          </button>
        )}

        {/* Admin Fault Simulation Actions */}
        {role === 'admin' && (
          <div className="flex items-center gap-2 pl-2 border-l border-[#E5E7EB]">
            <button
              onClick={() => onInjectFault('directory_circuit_break')}
              className="inline-flex items-center gap-1 bg-[#FFF4ED] hover:bg-[#FFE6D5] text-[#B54708] border border-[#FDB022] text-xs font-medium px-2.5 py-1.5 rounded-md transition-colors"
            >
              <Zap className="w-3.5 h-3.5" />
              <span>Inject Directory Outage</span>
            </button>
            <button
              onClick={() => onInjectFault('recover')}
              className="inline-flex items-center gap-1 bg-[#ECFDF3] hover:bg-[#D1FADF] text-[#027A48] border border-[#A6F4C5] text-xs font-medium px-2.5 py-1.5 rounded-md transition-colors"
            >
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>Recover All Faults</span>
            </button>
          </div>
        )}
      </div>
    </header>
  );
};
