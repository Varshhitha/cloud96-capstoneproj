import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import React from 'react';
import { MetricsBar } from '../src/components/MetricsBar';
import { CatalogueTable } from '../src/components/CatalogueTable';

describe('Frontend Component Tests', () => {
  it('renders metrics bar with correct counts', () => {
    const health = {
      status: 'healthy' as const,
      mode: 'full-operational',
      database_connected: true,
      directory_connected: true,
      entities_count: 60,
      staleness_breakdown: { ACTIVE: 42, STALE: 12, ORPHANED: 6, UNKNOWN: 0 },
      timestamp: new Date().toISOString(),
    };
    render(<MetricsBar health={health} />);
    expect(screen.getByText('60')).toBeDefined();
    expect(screen.getByText('42')).toBeDefined();
    expect(screen.getByText('12')).toBeDefined();
    expect(screen.getByText('6')).toBeDefined();
  });

  it('renders catalogue table with entities', () => {
    const mockEntities = [
      {
        id: 'svc-auth',
        name: 'Auth Service',
        namespace: 'default',
        kind: 'service',
        tier: 'TIER-1',
        team: 'platform',
        owner_ref: 'lead@platform.example.org',
        owner_status: 'VALID' as const,
        lifecycle: 'production',
        staleness_state: 'ACTIVE' as const,
        confidence: 0.95,
        last_verified: new Date().toISOString(),
        evidence_summary: {},
      }
    ];
    render(<CatalogueTable entities={mockEntities} onSelect={() => {}} />);
    expect(screen.getByText('svc-auth')).toBeDefined();
    expect(screen.getByText('ACTIVE')).toBeDefined();
  });
});
