# ADR-002: O2 Catalogue Derivation Strategy (Approach A vs Approach B)
**Status:** ACCEPTED  
**Date:** 2026-11-22  

### Context
O2 serves as the reference derivation baseline. We evaluate two architectural approaches for deriving catalogue entries:
* **Approach A (Static Parser):** Purely static parsing of repository files (`catalog-info.yaml`, `CODEOWNERS`, Kubernetes deployment manifests, and git history logs).
* **Approach B (Hybrid Runtime & Registry Scanner):** Active cluster discovery (querying live Kubernetes API endpoints) combined with repository scanning.

### Trade-Off Comparison

| Evaluation Dimension | Approach A: Static Parsing | Approach B: Hybrid Runtime/Registry | Selected Winner |
|---|---|---|---|
| **Cold-Start Portability** | **High** (works offline on raw repos/manifests without live cluster access) | **Medium** (requires live kubeconfig or port-forwarding) | **Approach A** |
| **Deterministic Reproducibility** | **Perfect** (purely functional derivation from versioned filesystem artifacts) | **Variable** (subject to cluster timing, pod churn, and network drops) | **Approach A** |
| **Derivation Completeness** | **High** (extracts authors, commit share, image tags, ports, env vars) | **High** (adds live pod IP and dynamic node placement) | **Tie** |
| **System Boundary Separation** | **Clean** (keeps O2 derivation strictly separated from O3 runtime signals) | **Coupled** (blurs boundary between baseline derivation and runtime staleness) | **Approach A** |
| **Compute Overhead** | **Very Low** (sub-50ms regex/ast parse per estate) | **Medium** (TLS handshakes and k8s API rate limits) | **Approach A** |

### Decision
We select **Approach A** as the primary reference O2 derivation pipeline. Both approaches are maintained behind a unified `Deriver.derive(snapshot)` interface. Keeping Approach A as the baseline provides an unpolluted reference that can be rigorously compared against the O3 runtime contribution.
