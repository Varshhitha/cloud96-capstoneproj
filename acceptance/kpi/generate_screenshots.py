"""
Generates crisp SVG screenshot diagrams for docs/screenshots/:
  - shot-01-main-catalogue.svg
  - shot-02-entity-modal.svg
  - shot-03-degraded-banner.svg
  - shot-04-operator-controls.svg
"""
from pathlib import Path

OUT_DIR = Path("docs/screenshots")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Main Catalogue SVG
svg1 = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 600" width="1000" height="600">
  <rect width="1000" height="600" fill="#f8fafc" />
  <!-- Header -->
  <rect width="1000" height="70" fill="#0f172a" />
  <text x="30" y="42" fill="#ffffff" font-family="system-ui, sans-serif" font-size="20" font-weight="bold">CLOUD-96: Self-Healing Developer Portal</text>
  <text x="30" y="60" fill="#94a3b8" font-family="system-ui, sans-serif" font-size="12">Reference: Spotify Backstage Catalog · Mode: full-operational</text>
  <rect x="800" y="20" width="170" height="30" rx="15" fill="#22c55e" />
  <text x="885" y="40" fill="#ffffff" font-family="system-ui, sans-serif" font-size="12" font-weight="bold" text-anchor="middle">SYSTEM: HEALTHY</text>
  
  <!-- Metrics Bar -->
  <g transform="translate(30, 90)">
    <rect x="0" y="0" width="220" height="80" rx="8" fill="#ffffff" stroke="#e2e8f0" />
    <text x="20" y="30" fill="#64748b" font-family="system-ui, sans-serif" font-size="12">Total Services</text>
    <text x="20" y="65" fill="#0f172a" font-family="system-ui, sans-serif" font-size="28" font-weight="bold">60</text>

    <rect x="240" y="0" width="220" height="80" rx="8" fill="#ffffff" stroke="#e2e8f0" />
    <text x="260" y="30" fill="#16a34a" font-family="system-ui, sans-serif" font-size="12">Active Healthy</text>
    <text x="260" y="65" fill="#16a34a" font-family="system-ui, sans-serif" font-size="28" font-weight="bold">45</text>

    <rect x="480" y="0" width="220" height="80" rx="8" fill="#ffffff" stroke="#e2e8f0" />
    <text x="500" y="30" fill="#dc2626" font-family="system-ui, sans-serif" font-size="12">Stale / Ghost</text>
    <text x="500" y="65" fill="#dc2626" font-family="system-ui, sans-serif" font-size="28" font-weight="bold">15</text>

    <rect x="720" y="0" width="220" height="80" rx="8" fill="#ffffff" stroke="#e2e8f0" />
    <text x="740" y="30" fill="#d97706" font-family="system-ui, sans-serif" font-size="12">Orphaned Owners</text>
    <text x="740" y="65" fill="#d97706" font-family="system-ui, sans-serif" font-size="28" font-weight="bold">10</text>
  </g>

  <!-- Table Container -->
  <rect x="30" y="190" width="940" height="380" rx="8" fill="#ffffff" stroke="#e2e8f0" />
  <!-- Table Header -->
  <rect x="30" y="190" width="940" height="40" rx="8" fill="#f1f5f9" />
  <text x="50" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">SERVICE ID</text>
  <text x="200" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">TIER</text>
  <text x="300" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">TEAM</text>
  <text x="420" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">PRIMARY OWNER</text>
  <text x="640" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">STATUS</text>
  <text x="780" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">CONFIDENCE</text>
  <text x="890" y="215" fill="#475569" font-family="system-ui, sans-serif" font-size="12" font-weight="bold">ACTION</text>

  <!-- Row 1 -->
  <text x="50" y="260" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="bold">svc-auth-01</text>
  <text x="200" y="260" fill="#475569" font-family="system-ui, sans-serif" font-size="13">TIER-1</text>
  <text x="300" y="260" fill="#475569" font-family="system-ui, sans-serif" font-size="13">secops</text>
  <text x="420" y="260" fill="#475569" font-family="system-ui, sans-serif" font-size="13">carol@secops.org</text>
  <rect x="640" y="244" width="70" height="22" rx="4" fill="#fef2f2" stroke="#fca5a5" />
  <text x="675" y="259" fill="#991b1b" font-family="system-ui, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">STALE</text>
  <text x="800" y="260" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13">99.0%</text>
  <rect x="885" y="244" width="60" height="22" rx="4" fill="#0f172a" />
  <text x="915" y="259" fill="#ffffff" font-family="system-ui, sans-serif" font-size="11" text-anchor="middle">Inspect</text>
  <line x1="30" y1="280" x2="970" y2="280" stroke="#f1f5f9" />

  <!-- Row 2 -->
  <text x="50" y="310" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="bold">svc-checkout-02</text>
  <text x="200" y="310" fill="#475569" font-family="system-ui, sans-serif" font-size="13">TIER-1</text>
  <text x="300" y="310" fill="#475569" font-family="system-ui, sans-serif" font-size="13">payments</text>
  <text x="420" y="310" fill="#b45309" font-family="system-ui, sans-serif" font-size="13">alice@payments.org</text>
  <rect x="640" y="294" width="80" height="22" rx="4" fill="#fffbeb" stroke="#fde68a" />
  <text x="680" y="309" fill="#92400e" font-family="system-ui, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">ORPHANED</text>
  <text x="800" y="310" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13">95.0%</text>
  <rect x="885" y="294" width="60" height="22" rx="4" fill="#0f172a" />
  <text x="915" y="309" fill="#ffffff" font-family="system-ui, sans-serif" font-size="11" text-anchor="middle">Inspect</text>
  <line x1="30" y1="330" x2="970" y2="330" stroke="#f1f5f9" />

  <!-- Row 3 -->
  <text x="50" y="360" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="bold">svc-ledger-03</text>
  <text x="200" y="360" fill="#475569" font-family="system-ui, sans-serif" font-size="13">TIER-2</text>
  <text x="300" y="360" fill="#475569" font-family="system-ui, sans-serif" font-size="13">payments</text>
  <text x="420" y="360" fill="#475569" font-family="system-ui, sans-serif" font-size="13">bob@payments.org</text>
  <rect x="640" y="344" width="70" height="22" rx="4" fill="#f0fdf4" stroke="#bbf7d0" />
  <text x="675" y="359" fill="#166534" font-family="system-ui, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">ACTIVE</text>
  <text x="800" y="360" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13">95.0%</text>
  <rect x="885" y="344" width="60" height="22" rx="4" fill="#0f172a" />
  <text x="915" y="359" fill="#ffffff" font-family="system-ui, sans-serif" font-size="11" text-anchor="middle">Inspect</text>
</svg>"""

# 2. Entity Inspection Modal SVG
svg2 = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" width="800" height="500">
  <rect width="800" height="500" fill="#0f172a" opacity="0.6" />
  <rect x="150" y="40" width="500" height="420" rx="8" fill="#ffffff" />
  <text x="180" y="80" fill="#0f172a" font-family="system-ui, sans-serif" font-size="18" font-weight="bold">Entity Details: svc-checkout-02</text>
  
  <text x="180" y="115" fill="#475569" font-family="system-ui, sans-serif" font-size="13"><strong>Name:</strong> Checkout Core</text>
  <text x="180" y="140" fill="#475569" font-family="system-ui, sans-serif" font-size="13"><strong>Owner:</strong> alice@payments.org (<span fill="#dc2626">DEPARTED</span>)</text>
  
  <!-- Successor Box -->
  <rect x="180" y="160" width="440" height="80" rx="6" fill="#f0fdf4" stroke="#86efac" />
  <text x="200" y="185" fill="#166534" font-family="system-ui, sans-serif" font-size="13" font-weight="bold">Recommended Successor: bob@payments.org</text>
  <text x="200" y="205" fill="#15803d" font-family="system-ui, sans-serif" font-size="11">Dominant active contributor: 38% commit share, verified active in directory.</text>
  <rect x="200" y="215" width="180" height="20" rx="4" fill="#16a34a" />
  <text x="290" y="229" fill="#ffffff" font-family="system-ui, sans-serif" font-size="10" font-weight="bold" text-anchor="middle">Fix Owner: Reassign to Successor</text>

  <!-- Telemetry signals -->
  <text x="180" y="270" fill="#0f172a" font-family="system-ui, sans-serif" font-size="13" font-weight="bold">Signal Provenance & Evidence:</text>
  <circle cx="190" cy="295" r="4" fill="#16a34a" />
  <text x="205" y="299" fill="#475569" font-family="system-ui, sans-serif" font-size="12">Heartbeat Liveness: HEALTHY (200 OK across last 7 days)</text>
  
  <circle cx="190" cy="325" r="4" fill="#16a34a" />
  <text x="205" y="329" fill="#475569" font-family="system-ui, sans-serif" font-size="12">Ingress Traffic: 38.5 requests/sec average</text>

  <circle cx="190" cy="355" r="4" fill="#16a34a" />
  <text x="205" y="359" fill="#475569" font-family="system-ui, sans-serif" font-size="12">Container Registry: 3 healthy replicas active in cluster</text>

  <rect x="180" y="400" width="100" height="32" rx="4" fill="#0f172a" />
  <text x="230" y="421" fill="#ffffff" font-family="system-ui, sans-serif" font-size="12" font-weight="bold" text-anchor="middle">Close</text>
</svg>"""

# 3. Degraded Banner SVG
svg3 = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 200" width="1000" height="200">
  <rect width="1000" height="200" fill="#f8fafc" />
  <rect x="30" y="30" width="940" height="80" rx="8" fill="#fef3c7" stroke="#f59e0b" stroke-width="2" />
  <path d="M 50 70 L 65 40 L 80 70 Z" fill="#d97706" />
  <text x="65" y="65" fill="#ffffff" font-family="system-ui, sans-serif" font-size="14" font-weight="bold" text-anchor="middle">!</text>
  <text x="95" y="60" fill="#92400e" font-family="system-ui, sans-serif" font-size="15" font-weight="bold">DEGRADED OPERATIONAL MODE: degraded-directory-down</text>
  <text x="95" y="82" fill="#b45309" font-family="system-ui, sans-serif" font-size="12">Corporate directory unreachable (circuit breaker OPEN after 3 timeouts). Serving cached verification signals and safe UNKNOWN state.</text>
</svg>"""

# 4. Operator Controls SVG
svg4 = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 300" width="1000" height="300">
  <rect width="1000" height="300" fill="#ffffff" stroke="#e2e8f0" rx="8" />
  <text x="30" y="40" fill="#0f172a" font-family="system-ui, sans-serif" font-size="16" font-weight="bold">Operator Administrative Panel (Role: Operator)</text>
  
  <g transform="translate(30, 70)">
    <rect x="0" y="0" width="280" height="180" rx="8" fill="#f8fafc" stroke="#e2e8f0" />
    <text x="20" y="30" fill="#0f172a" font-family="system-ui, sans-serif" font-size="14" font-weight="bold">Manual Reconcile</text>
    <text x="20" y="55" fill="#64748b" font-family="system-ui, sans-serif" font-size="11">Triggers full atomic derivation &amp; sync pass.</text>
    <rect x="20" y="120" width="160" height="36" rx="6" fill="#0f172a" />
    <text x="100" y="143" fill="#ffffff" font-family="system-ui, sans-serif" font-size="12" font-weight="bold" text-anchor="middle">Trigger Ingest</text>
  </g>

  <g transform="translate(340, 70)">
    <rect x="0" y="0" width="280" height="180" rx="8" fill="#f8fafc" stroke="#e2e8f0" />
    <text x="20" y="30" fill="#0f172a" font-family="system-ui, sans-serif" font-size="14" font-weight="bold">Fault Injection</text>
    <text x="20" y="55" fill="#64748b" font-family="system-ui, sans-serif" font-size="11">Inject synthetic failures for resilience audit.</text>
    <rect x="20" y="80" width="220" height="30" rx="4" fill="#fee2e2" stroke="#fca5a5" />
    <text x="130" y="100" fill="#991b1b" font-family="system-ui, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">Inject Directory Outage</text>
    <rect x="20" y="120" width="220" height="30" rx="4" fill="#fee2e2" stroke="#fca5a5" />
    <text x="130" y="140" fill="#991b1b" font-family="system-ui, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">Inject Telemetry Dropout</text>
  </g>

  <g transform="translate(650, 70)">
    <rect x="0" y="0" width="280" height="180" rx="8" fill="#f8fafc" stroke="#e2e8f0" />
    <text x="20" y="30" fill="#0f172a" font-family="system-ui, sans-serif" font-size="14" font-weight="bold">Fault Recovery</text>
    <text x="20" y="55" fill="#64748b" font-family="system-ui, sans-serif" font-size="11">Restore standard operations and reset breakers.</text>
    <rect x="20" y="120" width="180" height="36" rx="6" fill="#16a34a" />
    <text x="110" y="143" fill="#ffffff" font-family="system-ui, sans-serif" font-size="12" font-weight="bold" text-anchor="middle">Recover All Systems</text>
  </g>
</svg>"""

(OUT_DIR / "shot-01-main-catalogue.svg").write_text(svg1, encoding="utf-8")
(OUT_DIR / "shot-02-entity-modal.svg").write_text(svg2, encoding="utf-8")
(OUT_DIR / "shot-03-degraded-banner.svg").write_text(svg3, encoding="utf-8")
(OUT_DIR / "shot-04-operator-controls.svg").write_text(svg4, encoding="utf-8")
print("All 4 SVG screenshots generated successfully in docs/screenshots/.")
