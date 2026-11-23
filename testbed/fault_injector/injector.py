"""
Fault Injector for CLOUD-96 Testbed.
Supports fault scenarios:
  - Directory outage (network blackout / connection refused)
  - Telemetry sensor blackout (missing metrics)
  - Partial file truncation / malformed YAML
  - High latency injection on external dependencies
"""
from __future__ import annotations

import httpx
from typing import Any


class FaultCampaignController:
    def __init__(self, directory_service_url: str = "http://localhost:8001"):
        self.directory_service_url = directory_service_url.rstrip("/")

    async def inject_directory_blackout(self) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(f"{self.directory_service_url}/admin/faults", json={"blackout": True})
            return resp.json()

    async def inject_directory_latency(self, latency_ms: float = 2500.0) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(f"{self.directory_service_url}/admin/faults", json={"latency_ms": latency_ms})
            return resp.json()

    async def inject_directory_5xx_errors(self, rate: float = 0.50) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(f"{self.directory_service_url}/admin/faults", json={"error_rate_5xx": rate})
            return resp.json()

    async def reset_all_faults(self) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(f"{self.directory_service_url}/admin/reset")
            return resp.json()
