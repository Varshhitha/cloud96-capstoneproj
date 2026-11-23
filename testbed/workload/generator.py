"""
Workload Generator for CLOUD-96 Developer Portal.
Simulates concurrent developer and on-call engineer queries ('Who owns X?', 'Is service X healthy?')
Records query traces, measures latency percentiles, and counts 5xx / failed requests.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class QueryRecord:
    timestamp_s: float
    service_id: str
    query_type: str  # "OWNER_LOOKUP" | "STALENESS_CHECK" | "CATALOGUE_GET"
    status_code: int
    latency_ms: float
    error: str | None = None


class WorkloadSimulator:
    def __init__(self, target_url: str = "http://localhost:8000"):
        self.target_url = target_url.rstrip("/")

    async def run_load_test(
        self,
        service_ids: list[str],
        duration_s: float = 10.0,
        target_qps: float = 30.0,
    ) -> dict:
        import httpx

        records: list[QueryRecord] = []
        interval = 1.0 / target_qps if target_qps > 0 else 0.05
        end_time = time.monotonic() + duration_s

        async with httpx.AsyncClient(base_url=self.target_url, timeout=5.0) as client:
            while time.monotonic() < end_time:
                t0 = time.monotonic()
                svc_id = random.choice(service_ids)
                q_type = random.choice(["OWNER_LOOKUP", "STALENESS_CHECK", "CATALOGUE_GET"])

                try:
                    if q_type == "CATALOGUE_GET":
                        resp = await client.get(f"/entities/{svc_id}")
                    elif q_type == "OWNER_LOOKUP":
                        resp = await client.get(f"/entities/{svc_id}")
                    else:
                        resp = await client.get("/health")
                    lat = (time.monotonic() - t0) * 1000.0
                    records.append(QueryRecord(
                        timestamp_s=time.time(),
                        service_id=svc_id,
                        query_type=q_type,
                        status_code=resp.status_code,
                        latency_ms=round(lat, 2),
                    ))
                except Exception as e:
                    lat = (time.monotonic() - t0) * 1000.0
                    records.append(QueryRecord(
                        timestamp_s=time.time(),
                        service_id=svc_id,
                        query_type=q_type,
                        status_code=500,
                        latency_ms=round(lat, 2),
                        error=str(e),
                    ))

                # Rate control
                elapsed = time.monotonic() - t0
                if interval > elapsed:
                    await asyncio.sleep(interval - elapsed)

        # Compute summary metrics
        latencies = sorted([r.latency_ms for r in records]) if records else [0.0]
        total = len(records)
        failed = sum(1 for r in records if r.status_code >= 500)
        error_rate = (failed / total) if total > 0 else 0.0

        p50 = latencies[int(0.50 * (len(latencies) - 1))]
        p95 = latencies[int(0.95 * (len(latencies) - 1))]
        p99 = latencies[int(0.99 * (len(latencies) - 1))]

        return {
            "total_requests": total,
            "failed_requests": failed,
            "error_rate": round(error_rate, 4),
            "latency_p50_ms": round(p50, 2),
            "latency_p95_ms": round(p95, 2),
            "latency_p99_ms": round(p99, 2),
            "records": [asdict(r) for r in records],
        }
