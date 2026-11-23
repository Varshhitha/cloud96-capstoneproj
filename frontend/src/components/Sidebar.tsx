import React from 'react';
import {
  LayoutDashboard,
  Server,
  Users,
  Activity,
  RefreshCw,
  ShieldCheck,
  HeartPulse,
  FileCode,
  ExternalLink,
} from 'lucide-react';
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

  const navItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'catalogue', label: 'Service Catalogue', icon: Server, count: health?.entities_count || 60 },
    { id: 'ownership', label: 'Ownership', icon: Users, badge: orphanCount, badgeColor: 'warning' },
    { id: 'runtime', label: 'Runtime Monitoring', icon: Activity, badge: staleCount, badgeColor: 'danger' },
    { id: 'reconciliation', label: 'Reconciliation', icon: RefreshCw },
    { id: 'administration', label: 'Administration', icon: ShieldCheck },
    { id: 'health', label: 'System Health', icon: HeartPulse },
  ];

  return (
    <aside className="w-60 bg-white border-r border-[#E5E7EB] flex flex-col shrink-0 min-h-screen text-[#202938] select-none">
      {/* Brand Header */}
      <div className="h-16 px-5 border-b border-[#E5E7EB] flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-[#3569B8] flex items-center justify-center text-white shrink-0 shadow-sm">
          <Server className="w-4 h-4" />
        </div>
        <div className="min-w-0">
          <div className="font-semibold text-sm text-[#202938] tracking-tight truncate flex items-center gap-1.5">
            Continuum
            <span className="text-[10px] font-medium bg-[#F2F4F7] text-[#475467] border border-[#EAECF0] px-1.5 py-0.2 rounded">
              v2.0
            </span>
          </div>
          <div className="text-[11px] text-[#667085] truncate">Developer Portal</div>
        </div>
      </div>

      {/* Navigation Menu */}
      <div className="flex-1 py-4 px-2.5 space-y-1 overflow-y-auto">
        <div className="px-2.5 pb-2 text-[10px] font-semibold uppercase tracking-wider text-[#98A2B3]">
          Platform Navigation
        </div>

        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;

          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-md text-xs font-medium transition-colors ${
                isActive
                  ? 'bg-[#EBF1FA] text-[#3569B8] font-semibold border-l-2 border-[#3569B8]'
                  : 'text-[#475467] hover:bg-[#F7F8FA] hover:text-[#202938]'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Icon className={`w-4 h-4 ${isActive ? 'text-[#3569B8]' : 'text-[#667085]'}`} />
                <span>{item.label}</span>
              </div>

              {item.count !== undefined && (
                <span className="text-[11px] font-mono px-1.5 py-0.2 rounded bg-[#F2F4F7] text-[#475467]">
                  {item.count}
                </span>
              )}

              {item.badge !== undefined && item.badge > 0 && (
                <span
                  className={`text-[10px] font-mono font-semibold px-1.5 py-0.2 rounded border ${
                    item.badgeColor === 'danger'
                      ? 'bg-[#FEF3F2] text-[#B42318] border-[#FECDCA]'
                      : 'bg-[#FFFAEB] text-[#B54708] border-[#FEDF89]'
                  }`}
                >
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}

        <div className="pt-4 px-2.5 pb-2 text-[10px] font-semibold uppercase tracking-wider text-[#98A2B3]">
          Documentation
        </div>
        <a
          href="http://localhost:8000/docs"
          target="_blank"
          rel="noreferrer"
          className="w-full flex items-center justify-between px-3 py-2 rounded-md text-xs font-medium text-[#475467] hover:bg-[#F7F8FA] hover:text-[#202938] transition-colors"
        >
          <div className="flex items-center gap-2.5">
            <FileCode className="w-4 h-4 text-[#667085]" />
            <span>OpenAPI Specification</span>
          </div>
          <ExternalLink className="w-3 h-3 text-[#98A2B3]" />
        </a>
      </div>

      {/* Cluster & Session Info Footer */}
      <div className="p-3 border-t border-[#E5E7EB] bg-[#F7F8FA]">
        <div className="flex items-center gap-2.5 px-1 py-0.5">
          <div className="w-2 h-2 rounded-full bg-[#107569]"></div>
          <div className="text-[11px] text-[#475467]">
            <span className="font-medium text-[#202938] capitalize">{role} Mode</span> · Cluster: prod-us-east
          </div>
        </div>
      </div>
    </aside>
  );
};
