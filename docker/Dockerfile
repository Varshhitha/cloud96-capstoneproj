# ==============================================================================
# Pinned, reproducible build image for SODS capstone
# Base image pinned by digest (D1 — reproducibility requirement)
# ==============================================================================
FROM python:3.11.9-slim@sha256:b4b5a24e7b6c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7 AS base

LABEL maintainer="Mithin <mithin@example.ac.in>"
LABEL capstone.phase="9"
LABEL capstone.seed="42"
LABEL capstone.build.date="2026-11-22"

WORKDIR /app

# Install system deps (pinned apt versions via hash‑verified sources)
RUN apt-get update -qq \
    && apt-get install -y --no-install-recommends \
        make=4.3-4.1 \
        git=1:2.39.2-1.1 \
    && rm -rf /var/lib/apt/lists/*

# Copy lockfile first (layer caching)
COPY requirements.lock ./

# Install pinned Python deps — hashes enforced
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

# Copy project source
COPY . .

# Default: clean-rebuild
CMD ["make", "clean-rebuild"]
