export interface Entity {
  id: string;
  name: string;
  namespace: string;
  kind: string;
  tier: string;
  team: string;
  owner_ref: string;
  owner_status: 'VALID' | 'DEPARTED' | 'TRANSFERRED' | 'GROUP_EMPTY' | 'UNKNOWN';
  suggested_successor?: string;
  successor_reason?: string;
  lifecycle: string;
  docs_url?: string;
  source_url?: string;
  staleness_state: 'ACTIVE' | 'STALE' | 'UNKNOWN' | 'ORPHANED';
  confidence: number;
  last_verified: string;
  evidence_summary: {
    stale_reasons?: string[];
    signals?: Record<string, any>;
    owner_warning?: string;
  };
}

export interface HealthStatus {
  status: 'healthy' | 'degraded';
  mode: string;
  database_connected: boolean;
  directory_connected: boolean;
  entities_count: number;
  staleness_breakdown: Record<string, number>;
  timestamp: string;
}
