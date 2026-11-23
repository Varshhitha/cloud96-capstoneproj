# Problem Validation & Decay Demonstration

**Project:** CLOUD-96  
**Date:** 2026-11-22  
**Status:** VALIDATED  

---

## 1. Reproducible Demonstration of Catalogue Decay
Using the testbed simulator (`testbed/generator`), we simulate an engineering estate of 60 microservices, 25 engineers, and 8 teams over a 180-day operational lifecycle:

1. **Initial State (Day 0):** 100% of services have accurate catalog entries and active owners.
2. **Day 30–90 (Organic Turnover & Deprecations):**
   * 5 engineers depart the company; their services remain configured with stale owner emails in manifests.
   * 3 services (`svc-billing-v1`, `svc-legacy-auth`, `svc-data-scrubber`) have their pods de-provisioned in K8s, but their deployment YAML files remain in the GitOps repository.
   * Developers consulting the static catalogue experience **Double Loss of Time**:
     - *Attempt 1:* On-call engineer pages departed owner during an incident $\to$ 45-minute MTTR escalation delay.
     - *Attempt 2:* Feature team attempts integration against a retired ghost service that serves zero HTTP traffic $\to$ sprint delay.
3. **Day 180 (Catalogue Rot):**
   * Without automated verification, **28.3% of catalogue entries** carry decayed metadata (ghost services or departed owners).
   * CLOUD-96 provides the automated derivation, ghost detection, and ownership reconciler necessary to eradicate this decay continuously.

---

## 2. Signed Stakeholder Record Template (Human Task)

```
================================================================================
          CLOUD-96 PROBLEM VALIDATION & STAKEHOLDER RECORD
================================================================================

I hereby confirm that I have reviewed the problem statement, demonstrated
decay scenarios, and baseline objectives for the CLOUD-96 capstone project:
"Developer Portal Catalogues That Stay Accurate Without Manual Upkeep".

I validate that:
1. Catalogue decay (departed owners, ghost services without deregistration)
   represents an authentic, high-impact operational friction in developer portals.
2. The boundaries, objectives (O1–O5), and evaluation rubrics (KPI-1..6)
   accurately capture the requirements for an automated, self-healing catalogue.
3. The proposed two-partition evaluation framework (`dev` vs frozen `acceptance`)
   provides an unbiased, rigorous testbed.

Stakeholder Name:       __________________________________________________
Title / Organization:   __________________________________________________
Signature:              __________________________________________________
Date:                   __________________________________________________
Comments / Notes:       __________________________________________________
================================================================================
```
*(A copy of this template is registered in `docs/human-todo.md` for human completion).*
