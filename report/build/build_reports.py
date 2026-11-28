"""
Build script for CLOUD-96 Capstone Final Report (TEAM and INDIVIDUAL variants).
Produces:
  - report/CLOUD-96_Final_Report_TEAM.docx + .pdf
  - report/CLOUD-96_Final_Report_INDIVIDUAL.docx + .pdf
Uses a two-pass Microsoft Word COM pagination loop to populate exact TOC,
List of Figures, and List of Tables page numbers verified against the final PDF.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import fitz  # PyMuPDF
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm, Pt

BUILD_DIR = Path(__file__).resolve().parent
if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

from content_data import (
    ABBREVIATIONS,
    ASSETS_DIR,
    EVIDENCE_DIR,
    REFERENCES,
    ROOT,
    get_team_context,
    load_raw_metrics,
)
from styles import (
    BLACK,
    BOX_FILL,
    CONTENT_WIDTH_MM,
    NAVY,
    TBL_BORDER_HEX,
    add_body,
    add_boxed_callout,
    add_bullet,
    add_chapter_title,
    add_figure,
    add_front_title,
    add_rich_text,
    add_runin_body,
    add_section_heading,
    add_styled_table,
    add_sub_heading,
    add_toc_entry,
    prevent_row_split,
    scrub_doc_metadata,
    set_cell_margins,
    set_cell_shading,
    set_table_borders,
    setup_page_and_styles,
)

REPORT_DIR = ROOT / "report"


def build_cover_and_inner_title(doc: Document, ctx: dict) -> None:
    logo_path = ASSETS_DIR / "kl_logo.png"

    def render_institution_header(space_after_dept: float = 10.0):
        lp = doc.add_paragraph(style="Normal")
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lp.paragraph_format.space_before = Pt(0)
        lp.paragraph_format.space_after = Pt(8)
        lp.add_run().add_picture(str(logo_path), width=Mm(54))

        for idx, line in enumerate([
            "KONERU LAKSHMAIAH EDUCATION FOUNDATION",
            "(DEEMED TO BE UNIVERSITY)",
            "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING",
        ]):
            p = doc.add_paragraph(style="Normal")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(space_after_dept if idx == 2 else 2)
            r = p.add_run(line)
            r.font.name = "Cambria"
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = NAVY

    # ---------------- PAGE 1: COVER ----------------
    render_institution_header(space_after_dept=10.0)

    for txt, sz, sa in [
        ("FINAL PROJECT REPORT", 16, 3),
        ("CLUSTER A \u2013 SOFTWARE SYSTEMS ENGINEERING", 12, 6),
        ("CONTINUUM DEVELOPER PORTAL: ENTERPRISE SELF-HEALING SERVICE CATALOGUE & OPERATIONAL INTELLIGENCE PLATFORM", 14.5, 16),
    ]:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(txt)
        r.font.name = "Cambria"
        r.font.size = Pt(sz)
        r.font.bold = True
        r.font.color.rgb = NAVY

    p_sub = doc.add_paragraph(style="Normal")
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(5)
    r_sub = p_sub.add_run("Submitted by")
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(12)
    r_sub.font.bold = True

    for mline in ctx["cover_members"]:
        pm = doc.add_paragraph(style="Normal")
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.line_spacing = 1.15
        pm.paragraph_format.space_before = Pt(0)
        pm.paragraph_format.space_after = Pt(4)
        add_rich_text(pm, mline, size_pt=12)

    p_g = doc.add_paragraph(style="Normal")
    p_g.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_g.paragraph_format.space_before = Pt(12)
    p_g.paragraph_format.space_after = Pt(3)
    rg = p_g.add_run("Under the Guidance of")
    rg.font.name = "Times New Roman"
    rg.font.size = Pt(12)
    rg.font.bold = True

    for idx, gline in enumerate([
        ctx["guide_name"],
        f"{ctx['guide_desig']}, {ctx['guide_emp']}",
        ctx["department"],
    ]):
        pg = doc.add_paragraph(style="Normal")
        pg.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pg.paragraph_format.line_spacing = 1.15
        pg.paragraph_format.space_before = Pt(0)
        pg.paragraph_format.space_after = Pt(2 if idx < 2 else 18)
        add_rich_text(pg, gline, size_pt=12)

    p_ay = doc.add_paragraph(style="Normal")
    p_ay.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ay.paragraph_format.space_before = Pt(16)
    p_ay.paragraph_format.space_after = Pt(2)
    ray = p_ay.add_run("Academic Year 2026\u20132027")
    ray.font.name = "Cambria"
    ray.font.size = Pt(12)
    ray.font.bold = True
    ray.font.color.rgb = NAVY

    p_mo = doc.add_paragraph(style="Normal")
    p_mo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mo.paragraph_format.space_before = Pt(0)
    p_mo.paragraph_format.space_after = Pt(10)
    rmo = p_mo.add_run("Submission Month and Year: November, 2026")
    rmo.font.name = "Times New Roman"
    rmo.font.size = Pt(12)

    # Cover Project Identity Box
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.rows[0].cells[0]
    cell.width = Mm(CONTENT_WIDTH_MM)
    set_cell_shading(cell, BOX_FILL)
    set_cell_margins(cell, top_dxa=65, bottom_dxa=65, left_dxa=100, right_dxa=100)
    set_table_borders(tbl, TBL_BORDER_HEX, "4")
    prevent_row_split(tbl.rows[0])
    cp = cell.paragraphs[0]
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.line_spacing = 1.15
    cp.paragraph_format.space_before = Pt(0)
    cp.paragraph_format.space_after = Pt(0)
    add_rich_text(
        cp,
        f"Project identity: Portal use-case ID: CLOUD-96  |  Team No.: {ctx['team_no']}  |  Approved cluster: Cluster A \u2013 Software Systems Engineering",
        size_pt=9,
        bold=True,
        color=NAVY,
    )

    # ---------------- PAGE 2: INNER TITLE PAGE ----------------
    p_brk = doc.add_paragraph(style="Normal")
    p_brk.paragraph_format.page_break_before = True
    p_brk.paragraph_format.space_before = Pt(0)
    p_brk.paragraph_format.space_after = Pt(0)
    p_brk.paragraph_format.line_spacing = 1.0
    render_institution_header(space_after_dept=8.0)

    for txt, sz, sa in [
        ("CONTINUUM DEVELOPER PORTAL: ENTERPRISE SELF-HEALING SERVICE CATALOGUE & OPERATIONAL INTELLIGENCE PLATFORM", 14.5, 5),
        ("Developer Portal Catalogues That Stay Accurate Without Manual Upkeep", 11.5, 10),
    ]:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(txt)
        r.font.name = "Cambria"
        r.font.size = Pt(sz)
        r.font.bold = True
        r.font.color.rgb = NAVY

    for line, bold_flag, col, sa in [
        ("A Capstone Project Report submitted in partial fulfilment", False, BLACK, 2),
        ("of the requirements for the award of the degree of", False, BLACK, 4),
        ("BACHELOR OF TECHNOLOGY", True, NAVY, 2),
        ("in", False, BLACK, 4),
        ("COMPUTER SCIENCE AND ENGINEERING", True, NAVY, 10),
        ("Submitted by", True, BLACK, 5),
    ]:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(line)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.bold = bold_flag
        r.font.color.rgb = col

    for mline in ctx["cover_members"]:
        pm = doc.add_paragraph(style="Normal")
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.line_spacing = 1.15
        pm.paragraph_format.space_before = Pt(0)
        pm.paragraph_format.space_after = Pt(4)
        add_rich_text(pm, mline.replace("  |  ", " (") + ")" if "  |  " in mline else mline, size_pt=12)

    pf = doc.add_paragraph(style="Normal")
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.paragraph_format.space_before = Pt(10)
    pf.paragraph_format.space_after = Pt(2)
    rpf = pf.add_run("Faculty Guide:")
    rpf.font.name = "Times New Roman"
    rpf.font.size = Pt(12)
    rpf.font.bold = True

    for gline in [ctx["guide_name"], f"{ctx['guide_desig']}, {ctx['guide_emp']}"]:
        pg2 = doc.add_paragraph(style="Normal")
        pg2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pg2.paragraph_format.line_spacing = 1.15
        pg2.paragraph_format.space_before = Pt(0)
        pg2.paragraph_format.space_after = Pt(2)
        add_rich_text(pg2, gline, size_pt=12)

    pay2 = doc.add_paragraph(style="Normal")
    pay2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pay2.paragraph_format.space_before = Pt(8)
    pay2.paragraph_format.space_after = Pt(0)
    ray2 = pay2.add_run("Academic Year 2026\u20132027")
    ray2.font.name = "Cambria"
    ray2.font.size = Pt(12)
    ray2.font.bold = True
    ray2.font.color.rgb = NAVY


def build_front_matter(doc: Document, ctx: dict, m: dict, page_map: dict[str, str]) -> tuple[list[tuple[str, str, float, bool]], list[tuple[str, str]], list[tuple[str, str]]]:
    is_ind = ctx["is_individual"]

    # ---------------- PAGE 3: DECLARATION ----------------
    add_front_title(doc, "STUDENT DECLARATION AND ORIGINALITY STATEMENT")
    if is_ind:
        add_body(
            doc,
            f"I declare that this capstone report titled \u201cContinuum Developer Portal: Enterprise Self-Healing Service Catalogue & Operational Intelligence Platform\u201d is a record of the project work carried out under the guidance of {ctx['guide']}. I confirm that the implementation details, results and claims included in the final submitted version are verified against the source code, experiment records and test logs. All external ideas and materials are acknowledged through appropriate citations. Any AI-assisted contribution is disclosed in the responsible-use statement."
        )
        add_body(doc, "I understand that the declaration must be signed and that the university may require an originality/plagiarism report.")
        for label_line in [
            "Student Name: ____________________________________________",
            "University ID: ____________________________________________",
            "Signature: _________________________   Date: ______________",
        ]:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(8)
            add_rich_text(p, label_line, size_pt=12)
    else:
        add_body(
            doc,
            f"We declare that this capstone report titled \u201cContinuum Developer Portal: Enterprise Self-Healing Service Catalogue & Operational Intelligence Platform\u201d is a record of the project work carried out by Team {ctx['team_no']} under the guidance of {ctx['guide']}. We confirm that the implementation details, results and claims included in this final report are verified against the team\u2019s source code, raw experiment records and execution logs. All external ideas and materials are acknowledged through appropriate citations. Supplementary AI-assisted contributions are disclosed in Table B and Table 14."
        )
        add_body(doc, "We understand that this declaration must be signed by all team members and that the university may require an originality and plagiarism verification report.")
        for mem in ctx["members"]:
            p1 = doc.add_paragraph()
            p1.paragraph_format.space_before = Pt(10)
            p1.paragraph_format.space_after = Pt(2)
            add_rich_text(p1, f"{mem['name']} ({mem['id']}):", size_pt=12, bold=True)
            p2 = doc.add_paragraph()
            p2.paragraph_format.space_before = Pt(0)
            p2.paragraph_format.space_after = Pt(8)
            add_rich_text(p2, "Signature: _________________________   Date: ______________", size_pt=12)

    # ---------------- PAGE 4: CERTIFICATE ----------------
    add_front_title(doc, "CERTIFICATE")
    if is_ind:
        add_body(
            doc,
            "This is to certify that the capstone project report entitled \u201cContinuum Developer Portal: Enterprise Self-Healing Service Catalogue & Operational Intelligence Platform\u201d is submitted by ________________________________________ (University ID: ________________), in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering, Koneru Lakshmaiah Education Foundation (Deemed to be University), during the Academic Year 2026\u20132027."
        )
    else:
        add_body(
            doc,
            f"This is to certify that the capstone project report entitled \u201cContinuum Developer Portal: Enterprise Self-Healing Service Catalogue & Operational Intelligence Platform\u201d (Portal Use-Case ID: CLOUD-96, Team No.: {ctx['team_no']}) is submitted by the students listed below, in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering, Koneru Lakshmaiah Education Foundation (Deemed to be University), during the Academic Year 2026\u20132027."
        )
    add_body(
        doc,
        f"The project work was carried out under the guidance of {ctx['guide']}. Final certification is subject to verification of the submitted implementation, research diary, review-gate records and evidence package."
    )
    if not is_ind:
        for mem in ctx["members"]:
            pm = doc.add_paragraph()
            pm.paragraph_format.space_before = Pt(2)
            pm.paragraph_format.space_after = Pt(4)
            add_rich_text(pm, f"\u2022  {mem['name']} ({mem['id']})", size_pt=12)

    psig1 = doc.add_paragraph()
    psig1.paragraph_format.space_before = Pt(34)
    psig1.paragraph_format.space_after = Pt(12)
    add_rich_text(psig1, "Faculty Guide: ________________________    Head of Department: ________________________", size_pt=12)
    psig2 = doc.add_paragraph()
    psig2.paragraph_format.space_before = Pt(0)
    psig2.paragraph_format.space_after = Pt(34)
    add_rich_text(psig2, "Date: ______________                       Date: ______________", size_pt=12)
    psig3 = doc.add_paragraph()
    psig3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    psig3.paragraph_format.space_before = Pt(12)
    psig3.paragraph_format.space_after = Pt(10)
    add_rich_text(psig3, "External Examiner: ________________________", size_pt=12)
    psig4 = doc.add_paragraph()
    psig4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_rich_text(psig4, "Date: ______________", size_pt=12)

    # ---------------- PAGE 5: ACKNOWLEDGEMENTS ----------------
    add_front_title(doc, "ACKNOWLEDGEMENTS")
    subj = "The author expresses" if is_ind else f"Team {ctx['team_no']} expresses"
    also = "The author also acknowledges" if is_ind else "The team also acknowledges"
    thanks = "The author thanks" if is_ind else "The team thanks"
    add_body(
        doc,
        f"{subj} sincere gratitude to the faculty guide, {ctx['guide']}, for continuous mentorship, technical guidance and constructive feedback throughout the design and verification of the Continuum Developer Portal (CLOUD-96)."
    )
    add_body(
        doc,
        f"{also} the Department of Computer Science and Engineering and Koneru Lakshmaiah Education Foundation (Deemed to be University) for providing the academic framework and computing environment in which this capstone work was undertaken. {thanks} all project review panel members and evaluators whose assessments strengthened the verification boundary and engineering rigour of this work."
    )

    # ---------------- PAGE 6: STRUCTURED ABSTRACT ----------------
    add_front_title(doc, "STRUCTURED ABSTRACT")
    k2 = m["kpi2"]
    k4 = m["kpi4"]
    k5_live = m["kpi5"]["declared_50_qps_test"]
    k6_live = m["kpi6"]
    abs_segments = [
        (
            "Problem and stakeholder. ",
            "Internal developer portals rely on static GitOps YAML files (catalog-info.yaml) to record microservice ownership and lifecycle state. When engineers depart or services are decommissioned without repository updates, stale descriptors mislead on-call responders and platform engineers during incident triage.",
        ),
        (
            "Mandate and integrated delivery. ",
            f"Portal use-case CLOUD-96 (Team {ctx['team_no']}) requires a developer portal catalogue that stays accurate without routine manual upkeep. It is delivered as an integrated local platform comprising a FastAPI + SQLAlchemy 2.x SQLite backend (cloud96.db), a React 18 TypeScript portal, a mock HR/LDAP directory service, a deterministic 180-day testbed generator and an independent acceptance suite.",
        ),
        (
            "Method, design and realisation. ",
            "The O2 derivation engine parses raw Kubernetes Deployment manifests, catalog-info.yaml descriptors and .gitlog files using regular expressions, isolating malformed inputs into a SQLite quarantine table. The O3 detector triangulates healthy pod counts, ingress HTTP QPS and tier commit-age policies while rejecting transient liveness-probe flapping. The O4 verifier queries the HR/LDAP directory behind a 300 s TTL cache, a 2.0 s timeout, a 3-strike circuit breaker (30 s half-open), ranked Git-contributor successors and fail-closed UNKNOWN banners.",
        ),
        (
            "Most important result. ",
            f"In simulation experiments on the frozen SHA-256-sealed Seed 999 dataset (60 services, 180 days, 1,560 observations), Continuum achieved {k2['kpi2_accuracy_percent']:.2f}% accuracy versus {k2['o2_baseline_percent']:.2f}% for O2 (95% cluster bootstrap CI [{k2['uncertainty_analysis']['cluster_bootstrap_ci_95_over_services'][0]:.2f}%, {k2['uncertainty_analysis']['cluster_bootstrap_ci_95_over_services'][1]:.2f}%]) and {k4['final_system_percent']:.2f}% fault recovery versus {k4['o2_baseline_percent']:.2f}% over 250 synthetic events (Seed 505). In live loopback socket benchmarks, it achieved 0.00% errors at 50 req/s for 60 s (vs {k5_live['o2_baseline']['error_rate']*100:.2f}% for O2-raw) and {k6_live['final_system']['latency_p95_ms']:.1f} ms p95 latency (vs {k6_live['o2_raw_baseline']['latency_p95_ms']:.1f} ms).",
        ),
        (
            "Original contribution. ",
            "A deterministic O2/O3/O4 reconciliation architecture unifying malformed-input quarantine, pod-and-traffic ghost triangulation, circuit-broken successor attribution and leak-free dual-partition acceptance benchmarking.",
        ),
        (
            "Outcome, demonstrated impact and limitation. ",
            f"The repository passes 20/20 primary pytest and 2/2 Vitest checks; KPI-1 ({m['kpi1']['kpi1_mean_score']:.2f}) and KPI-3 ({m['kpi3']['kpi3_mean_score']:.2f}) remain provisional pending human raters. Simulation results are model outputs on single-host synthetic data; 8 TS6133 build errors, missing Playwright binary and unimplemented /people, /teams and /config routes remain open.",
        ),
    ]
    for lbl, seg in abs_segments:
        add_runin_body(doc, lbl, seg, space_after=3.5, line_spacing=1.35)
    add_runin_body(
        doc,
        "Keywords: ",
        "internal developer portal; service catalogue; ghost service detection; ownership decay; circuit breaker; degraded mode; cluster bootstrap.",
        space_after=2.0,
        line_spacing=1.35,
    )

    # ---------------- PAGE 7: PROJECT AT A GLANCE ----------------
    add_front_title(doc, "PROJECT AT A GLANCE")
    add_body(
        doc,
        "This page summarises the CLOUD-96 engineering problem, core self-healing mechanism, integrated software delivery, measured simulation and loopback evidence, and stated operational boundary.",
        space_after=6.0,
    )
    add_boxed_callout(doc, [
        ("Problem", "Static GitOps catalogue descriptors (catalog-info.yaml) retain departed owners and decommissioned ghost services, causing incident triage delays."),
        ("Actors", "Developer/on-call responder, platform operator, portal administrator and external HR/LDAP directory service."),
        ("Inputs", "Kubernetes *-deployment.yaml manifests, *-catalog-info.yaml descriptors, *.gitlog commit histories, 180-day telemetry JSON and directory user records."),
        ("Core mechanism", "O2 regex derivation + SQLite quarantine \u2192 O3 pod/QPS/commit-age triangulation \u2192 O4 3-strike circuit-broken directory check + ranked successor recommendation \u2192 atomic SQLite upsert."),
        ("Integrated software", "FastAPI + SQLAlchemy 2.x backend (cloud96.db); React 18 + TypeScript + Vite + Tailwind portal; Mock HR/LDAP FastAPI directory; Seeded 180-day simulator and acceptance suite."),
        ("Measured evidence", f"Simulation (Seed 999 / Seed 505): {k2['kpi2_accuracy_percent']:.2f}% accuracy vs {k2['o2_baseline_percent']:.2f}% O2 (95% CI [84.36%, 88.40%]); {k4['final_system_percent']:.2f}% vs {k4['o2_baseline_percent']:.2f}% fault recovery (N=250). Live loopback socket tests: 0.00% vs {k5_live['o2_baseline']['error_rate']*100:.2f}% error @ 50 req/s; {k6_live['final_system']['latency_p95_ms']:.1f} ms vs {k6_live['o2_raw_baseline']['latency_p95_ms']:.1f} ms p95; 20/20 primary pytest; 2/2 Vitest."),
        ("Boundary", "Single-machine evaluation on synthetic datasets; KPI-1/KPI-3 provisional; 8 TS6133 build errors, missing Playwright binary and unauthenticated endpoints remain open."),
    ])
    add_runin_body(
        doc,
        "How success is judged. ",
        "Specification KPI-2 (>= O2 + 3.0 pp across 1,560 simulated observations) and KPI-4 (>= O2 + 3.0 pp over >= 200 fault events) measure accuracy and resilience on frozen Seed 999 and Seed 505; KPI-5 (<= 0.80x O2 errors at 50 req/s) and KPI-6 (<= 0.80x O2-raw p95 latency) measure live socket performance; KPI-1 and KPI-3 evaluate rubric quality pending two human raters (Cohen\u2019s kappa >= 0.85); and negative tests NT-1..NT-5 (+ NT-X1, NT-X2) enforce fail-safe guardrails.",
        space_after=4.0,
    )

    # ---------------- PAGES 8-9: TEAM CONTRIBUTIONS & AI DISCLOSURE ----------------
    add_front_title(doc, "TEAM CONTRIBUTIONS AND RESPONSIBLE AI-TOOL DISCLOSURE")
    add_sub_heading(doc, "1. Team Contributions", navy=True)
    if is_ind:
        add_body(doc, "The CLOUD-96 project was planned as a collaborative architecture. Contribution entries below are anonymised as Member 1\u20134.")
    else:
        add_body(doc, f"Team {ctx['team_no']} executed the CLOUD-96 project under Cluster A \u2013 Software Systems Engineering with distinct non-overlapping technical ownership mapped across Objectives O1\u2013O5 (Table A).")

    contrib_rows = [
        [mem["name"], mem["id"], mem["assigned_role"], mem["objective"], mem["key_contribution"]]
        for mem in ctx["members"]
    ]
    add_styled_table(
        doc,
        headers=["Member Name", "University ID", "Assigned Role", "Objective", "Key Engineering Contribution"],
        rows=contrib_rows,
        col_widths_mm=[28.0, 22.0, 26.0, 17.5, 54.5],
        table_label_override="Table A. Integration responsibilities and technical objective mapping.",
        seq_table=False,
        font_pt=8.8,
    )

    p_ai_sub = doc.add_paragraph(style="Heading 3")
    p_ai_sub.paragraph_format.page_break_before = True
    p_ai_sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_ai_sub.paragraph_format.line_spacing = 1.15
    p_ai_sub.paragraph_format.space_before = Pt(0)
    p_ai_sub.paragraph_format.space_after = Pt(6)
    p_ai_sub.paragraph_format.keep_with_next = True
    r_ais = p_ai_sub.add_run("2. Responsible AI-Tool Disclosure")
    r_ais.font.name = "Times New Roman"
    r_ais.font.size = Pt(12)
    r_ais.font.bold = True
    r_ais.font.color.rgb = NAVY
    add_body(doc, "In accordance with academic integrity guidelines, AI-based tools—where consulted by team members—were restricted strictly to supplementary language editing, syntax reference and code boilerplate. Zero experimental data, test counts or performance results were fabricated by AI. Table B records the responsible-use register pending individual member sign-off.")
    ai_rows = [
        [mem["name"], mem["ai_tool"], mem["ai_context"], mem["ai_section"], mem["ai_check"]]
        for mem in ctx["members"]
    ]
    add_styled_table(
        doc,
        headers=["Member Identifier", "AI Tool / Model", "Task Context", "Report Section", "Human Oversight & Verification"],
        rows=ai_rows,
        col_widths_mm=[25.0, 25.0, 28.0, 26.0, 44.0],
        table_label_override="Table B. Responsible AI-tool usage disclosure and verification register.",
        seq_table=False,
        font_pt=8.5,
    )

    # ---------------- PAGES 10-13: TABLE OF CONTENTS ----------------
    toc_items = [
        ("CHAPTER 1   PROJECT CONTEXT, PROBLEM DEFINITION AND OBJECTIVES", "ch1", 0.0, True),
        ("1.1 Project identity", "1.1", 5.0, False),
        ("1.2 Problem context and source", "1.2", 5.0, False),
        ("1.3 Stakeholders and operating context", "1.3", 5.0, False),
        ("1.4 Problem statement and project goal", "1.4", 5.0, False),
        ("1.5 Scope, assumptions and constraints", "1.5", 5.0, False),
        ("1.6 O1\u2013O5 objectives and measurable criteria", "1.6", 5.0, False),
        ("1.7 Technical outcome versus real-world impact", "1.7", 5.0, False),
        ("1.8 Sustainable Development Goal linkage", "1.8", 5.0, False),
        ("1.9 Feasibility, ethics and safety boundary", "1.9", 5.0, False),
        ("1.10 Report organisation", "1.10", 5.0, False),
        ("CHAPTER 2   LITERATURE REVIEW, EXISTING SOLUTIONS AND IDENTIFIED GAP", "ch2", 0.0, True),
        ("2.1 Review approach and evidence boundary", "2.1", 5.0, False),
        ("2.2 Internal developer portals and service catalogues", "2.2", 5.0, False),
        ("2.3 Microservice architectural decay and ownership attribution", "2.3", 5.0, False),
        ("2.4 Resilience patterns: circuit breakers and runtime probes", "2.4", 5.0, False),
        ("2.5 Evaluation methodology: inter-rater reliability and cluster bootstrap", "2.5", 5.0, False),
        ("2.6 Comparison of approaches", "2.6", 5.0, False),
        ("2.7 Research gap", "2.7", 5.0, False),
        ("2.8 Positioning and design consequences", "2.8", 5.0, False),
        ("CHAPTER 3   REQUIREMENTS SPECIFICATION AND ACCEPTANCE CRITERIA", "ch3", 0.0, True),
        ("3.1 Actors and use cases", "3.1", 5.0, False),
        ("3.2 Functional requirements", "3.2", 5.0, False),
        ("3.3 Quality requirements and acceptance criteria", "3.3", 5.0, False),
        ("3.4 Data requirements", "3.4", 5.0, False),
        ("3.5 API and interface requirements", "3.5", 5.0, False),
        ("3.6 Security and privacy requirements", "3.6", 5.0, False),
        ("3.7 Deployment and operational requirements", "3.7", 5.0, False),
        ("3.8 Acceptance matrix", "3.8", 5.0, False),
        ("CHAPTER 4   SYSTEM ARCHITECTURE, DATA DESIGN AND ENGINEERING DECISIONS", "ch4", 0.0, True),
        ("4.1 Architecture alternatives", "4.1", 5.0, False),
        ("4.2 Context and component architecture", "4.2", 5.0, False),
        ("4.3 Data flow and ingestion workflow", "4.3", 5.0, False),
        ("4.4 Stale-service triangulation and degraded-mode design", "4.4", 5.0, False),
        ("4.5 End-to-end sequence", "4.5", 5.0, False),
        ("4.6 Database entity-relationship design", "4.6", 5.0, False),
        ("4.7 Trust boundaries, security architecture and deployment", "4.7", 5.0, False),
        ("4.8 Architecture decisions and trade-offs", "4.8", 5.0, False),
        ("CHAPTER 5   SYSTEM IMPLEMENTATION, INTEGRATION AND DEPLOYMENT", "ch5", 0.0, True),
        ("5.1 Implementation overview and repository structure", "5.1", 5.0, False),
        ("5.2 Operator web portal (React/TypeScript)", "5.2", 5.0, False),
        ("5.3 Backend API and persistence", "5.3", 5.0, False),
        ("5.4 Reference derivation, staleness detection and ownership verification", "5.4", 5.0, False),
        ("5.5 Testbed simulator and acceptance harness", "5.5", 5.0, False),
        ("5.6 Build, containerisation and release", "5.6", 5.0, False),
        ("CHAPTER 6   VERIFICATION, VALIDATION, SECURITY AND OPERATIONAL RELIABILITY", "ch6", 0.0, True),
        ("6.1 Verification strategy", "6.1", 5.0, False),
        ("6.2 Unit and component tests", "6.2", 5.0, False),
        ("6.3 Acceptance, negative and leakage-guard tests", "6.3", 5.0, False),
        ("6.4 Live API and portal verification", "6.4", 5.0, False),
        ("6.5 Security posture", "6.5", 5.0, False),
        ("6.6 Reliability and degraded-mode behaviour", "6.6", 5.0, False),
        ("6.7 Known defects and residual risks", "6.7", 5.0, False),
        ("CHAPTER 7   RESULTS, PERFORMANCE EVALUATION AND DISCUSSION", "ch7", 0.0, True),
        ("7.1 Evaluation environment and dual-partition protocol", "7.1", 5.0, False),
        ("7.2 Baselines and measured configurations", "7.2", 5.0, False),
        ("7.3 Catalogue accuracy over time", "7.3", 5.0, False),
        ("7.4 Fault-recovery campaign", "7.4", 5.0, False),
        ("7.5 Load and latency", "7.5", 5.0, False),
        ("7.6 Provisional rubric scores and rater status", "7.6", 5.0, False),
        ("7.7 Ablation and sensitivity", "7.7", 5.0, False),
        ("7.8 Test and build results", "7.8", 5.0, False),
        ("7.9 Discussion and interpretation", "7.9", 5.0, False),
        ("CHAPTER 8   OUTCOMES, IMPACT, SUSTAINABILITY AND FEASIBILITY", "ch8", 0.0, True),
        ("8.1 Planned versus achieved technical outcome", "8.1", 5.0, False),
        ("8.2 Stakeholder outcome", "8.2", 5.0, False),
        ("8.3 Intended impact versus demonstrated impact", "8.3", 5.0, False),
        ("8.4 SDG relevance", "8.4", 5.0, False),
        ("8.5 Ethics, privacy and inclusion", "8.5", 5.0, False),
        ("8.6 Feasibility and operational cost", "8.6", 5.0, False),
        ("8.7 Sustainability", "8.7", 5.0, False),
        ("8.8 Translation pathway", "8.8", 5.0, False),
        ("CHAPTER 9   PROJECT EXECUTION, REVIEW-GATE CLOSURE AND TEAM CONTRIBUTIONS", "ch9", 0.0, True),
        ("9.1 Semester and phase synthesis", "9.1", 5.0, False),
        ("9.2 Review gates and project closure", "9.2", 5.0, False),
        ("9.3 Risks, issues and changes", "9.3", 5.0, False),
        ("9.4 Evidence and reproducibility management", "9.4", 5.0, False),
        ("9.5 Team contributions", "9.5", 5.0, False),
        ("9.6 Professional, ethical and AI-tool responsibilities", "9.6", 5.0, False),
        ("CHAPTER 10   CONCLUSIONS, CONTRIBUTIONS, LIMITATIONS AND FUTURE WORK", "ch10", 0.0, True),
        ("10.1 Mandate-level conclusion", "10.1", 5.0, False),
        ("10.2 O1\u2013O5 conclusion", "10.2", 5.0, False),
        ("10.3 Contribution", "10.3", 5.0, False),
        ("10.4 Limitations", "10.4", 5.0, False),
        ("10.5 Recommendations", "10.5", 5.0, False),
        ("10.6 Final statement", "10.6", 5.0, False),
        ("REFERENCES", "refs", 0.0, True),
        ("APPENDIX A   IMPLEMENTED API ENDPOINTS, CONFIGURATION PARAMETERS AND DECISION STATES", "appa", 0.0, True),
        ("APPENDIX B   SCRIPT, TEST AND CONFIGURATION INVENTORY", "appb", 0.0, True),
        ("APPENDIX C   EVALUATION REPRODUCIBILITY RECORD", "appc", 0.0, True),
    ]

    add_front_title(doc, "TABLE OF CONTENTS")
    for label, key, indent, is_b in toc_items:
        bm = "_Toc_" + key.replace(".", "_")
        add_toc_entry(
            doc,
            label,
            page_map.get(key, "17"),
            indent_mm=indent,
            bold=is_b,
            size_pt=11.0,
            space_after=4.0 if is_b else 3.2,
            color=NAVY if is_b else BLACK,
            bookmark_ref=bm,
        )

    # ---------------- LIST OF FIGURES ----------------
    figures_list = [
        ("Figure 1. High-level context and component architecture of Continuum (CLOUD-96).", "fig1"),
        ("Figure 2. Level-1 Data Flow Diagram for ingestion, quarantine, triangulation and serving.", "fig2"),
        ("Figure 3. Reconciliation, stale-service triangulation and degraded-mode workflow.", "fig3"),
        ("Figure 4. End-to-end sequence for ingestion, circuit-breaker protection and inspection.", "fig4"),
        ("Figure 5. Relational entity-relationship schema of cloud96.db.", "fig5"),
        ("Figure 6. Runtime deployment and reproducible verification architecture.", "fig6"),
        ("Figure 7. Repository component and verification boundary layout.", "fig7"),
        ("Figure 8. Live FastAPI OpenAPI (/docs) interface displaying implemented endpoints.", "fig8"),
        ("Figure 9. Live React portal main catalogue view in healthy operational mode.", "fig9"),
        ("Figure 10. Live EntityModal displaying transferred owner and ranked successor recommendation.", "fig10"),
        ("Figure 11. Live React portal fail-closed UNKNOWN degraded-mode banner after directory shutdown.", "fig11"),
        ("Figure 12. Live React portal recovered to full-operational state after directory restart.", "fig12"),
        ("Figure 13. KPI-2 180-day catalogue accuracy across Seeds 202\u2013206 and frozen Seed 999 with 95% cluster bootstrap CI (simulation).", "fig13"),
        ("Figure 14. KPI-4 fault-recovery rates across 10 designed and unexpected categories (N = 250, Seed 505 simulation).", "fig14"),
        ("Figure 15. KPI-6 loopback socket latency (35 trials) and KPI-5 50 req/s open-loop error rate (live loopback).", "fig15"),
        ("Figure 16. O3 signal ablation and hysteresis window sensitivity on the dev partition (Seed 101 simulation).", "fig16"),
    ]
    add_front_title(doc, "LIST OF FIGURES")
    for cap, fkey in figures_list:
        add_toc_entry(doc, cap, page_map.get(fkey, "25"), indent_mm=0.0, bold=False, size_pt=11.0, space_after=3.5, bookmark_ref=f"_Fig_{fkey}")

    # ---------------- LIST OF TABLES ----------------
    tables_list = [
        ("Table 1. Comparison of service catalogue and staleness-detection approaches.", "tbl1"),
        ("Table 2. Objective-to-requirement-to-evidence acceptance matrix.", "tbl2"),
        ("Table 3. Implemented relational tables in backend/app/models/domain.py.", "tbl3"),
        ("Table 4. Verified technology stack and observed runtime versions.", "tbl4"),
        ("Table 5. Implementation completion status across CLOUD-96 features.", "tbl5"),
        ("Table 6. Negative and resilience test suite verification (NT-1..5, NT-X1..2).", "tbl6"),
        ("Table 7. Known defects, static analysis findings and residual risks.", "tbl7"),
        ("Table 8. Acceptance KPI scorecard on frozen Seed 999 simulation and live loopback tests.", "tbl8"),
        ("Table 9. KPI-4 fault-recovery campaign breakdown by category (N = 250, Seed 505 simulation).", "tbl9"),
        ("Table 10. O3 signal ablation and hysteresis sensitivity on dev Seed 101 simulation (n = 1,560).", "tbl10"),
        ("Table 11. Master test, build, static analysis and smoke verification summary.", "tbl11"),
        ("Table 12. Review-gate closure status and required sign-offs.", "tbl12"),
        ("Table 13. Summary of team contributions and objective ownership.", "tbl13"),
        ("Table 14. Responsible AI-tool disclosure and verification register.", "tbl14"),
        ("Table 15. Implemented REST API endpoints across backend core and mock directory.", "tbl15"),
        ("Table 16. Application configuration parameters (CLOUD96_* prefix, secrets redacted).", "tbl16"),
        ("Table 17. Repository script, test, and evidence inventory.", "tbl17"),
    ]
    add_front_title(doc, "LIST OF TABLES")
    for cap, tkey in tables_list:
        add_toc_entry(doc, cap, page_map.get(tkey, "25"), indent_mm=0.0, bold=False, size_pt=11.0, space_after=3.5, bookmark_ref=f"_Tbl_{tkey}")

    # ---------------- LIST OF ABBREVIATIONS ----------------
    add_front_title(doc, "LIST OF ABBREVIATIONS AND ACRONYMS")
    for term, meaning in ABBREVIATIONS:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0.5)
        p.paragraph_format.space_after = Pt(1.8)
        add_rich_text(p, f"{term} \u2013 {meaning}", size_pt=11.5)

    return toc_items, figures_list, tables_list


def build_chapters_and_appendices(doc: Document, ctx: dict, m: dict) -> None:
    is_ind = ctx["is_individual"]
    k1 = m["kpi1"]
    k2 = m["kpi2"]
    k3 = m["kpi3"]
    k4 = m["kpi4"]
    k5_live = m["kpi5"]["declared_50_qps_test"]
    k6_live = m["kpi6"]
    abl = m["ablation"]
    sens = m["sensitivity"]

    # ==================== CHAPTER 1 ====================
    add_chapter_title(doc, 1, "PROJECT CONTEXT, PROBLEM DEFINITION AND OBJECTIVES")

    add_section_heading(doc, "1.1", "Project identity")
    add_body(
        doc,
        f"The capstone project, titled \u201cContinuum Developer Portal: Enterprise Self-Healing Service Catalogue & Operational Intelligence Platform\u201d (portal use-case CLOUD-96; subtitle \u201cDeveloper Portal Catalogues That Stay Accurate Without Manual Upkeep\u201d), is undertaken under Cluster A \u2013 Software Systems Engineering in the {ctx['department']}, Koneru Lakshmaiah Education Foundation (Deemed to be University), for the Academic Year 2026\u20132027 (submission month: November, 2026)."
    )
    add_sub_heading(doc, "Project Details")
    add_bullet(doc, "CLOUD-96", lead_bold="Portal Use-Case ID: ")
    add_bullet(doc, ctx["team_no"], lead_bold="Batch and Team Number: ")
    add_bullet(doc, "Cluster A \u2013 Software Systems Engineering", lead_bold="Approved Cluster: ")
    add_bullet(doc, ctx["specialization"], lead_bold="Dominant Specialization: ")
    add_bullet(doc, ctx["guide"], lead_bold="Faculty Guide: ")

    if not is_ind:
        add_sub_heading(doc, "Project Team Members")
        for idx, mem in enumerate(ctx["members"], start=1):
            p = doc.add_paragraph(style="Normal")
            p.paragraph_format.left_indent = Mm(6)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(3)
            add_rich_text(p, f"{idx}. {mem['name']} \u2013 {mem['id']} ({mem['assigned_role']}; Objectives: {mem['objective']})", size_pt=12)
    else:
        add_sub_heading(doc, "Student Author")
        add_bullet(doc, "__________ \u2013 __________ (Individual report copy; team roles referenced anonymously as Member 1\u20134 in contribution sections).")

    add_section_heading(doc, "1.2", "Problem context and source")
    add_body(
        doc,
        "Microservice-oriented engineering organisations rely on internal developer portals and centralised software catalogues—exemplified by Spotify Backstage—to track service ownership, operational tiers, source repositories and on-call escalation paths [1]. Standard GitOps catalogues store these declarations in static descriptor files (catalog-info.yaml and CODEOWNERS) co-located with source code. When teams reorganise, engineers leave or legacy microservices are deleted from Kubernetes clusters without corresponding repository pull requests, catalogue records diverge silently from production reality."
    )
    add_body(
        doc,
        "Within the project\u2019s problem-validation model (docs/problem-validation.md), an uncurated estate of 60 services, 25 engineers and 8 teams simulated over 180 days accumulated 28.3% decayed metadata by Day 180. During incidents, responders consulting stale entries suffer a \u201cdouble loss of time\u201d: first paging departed owners or attempting integration against decommissioned endpoints, and then manually reconstructing active ownership from Git histories and cluster state."
    )

    add_section_heading(doc, "1.3", "Stakeholders and operating context")
    add_body(
        doc,
        "Four primary stakeholders interact with CLOUD-96: (1) software developers and on-call responders, who query service ownership, staleness state and confidence indicators during development or incident triage; (2) platform and DevOps engineers, who trigger reconciliation runs, inspect quarantined descriptors and review successor recommendations; (3) portal administrators, who manage fault-injection simulations and monitor circuit-breaker health; and (4) the external HR/LDAP corporate directory, queried over HTTP to verify active staff status."
    )
    add_body(
        doc,
        "The implemented system comprises a FastAPI backend, SQLite persistence (cloud96.db), a React 18 TypeScript single-page application, a deterministic 180-day testbed generator, a mock HR/LDAP directory server and an independent acceptance suite. All measurements in this report originate from local single-host execution; they do not establish live production Kubernetes cluster integration."
    )

    add_section_heading(doc, "1.4", "Problem statement and project goal")
    add_runin_body(
        doc,
        "Problem statement: ",
        "Static developer portal catalogues degrade into inaccurate registries because employee departures, internal transfers and infrastructure teardowns occur faster than engineers update manual YAML descriptors. Naive remedies fail in isolation: single-signal commit-age thresholds misclassify stable Tier-1 services as stale, uncorroborated liveness probes raise false alarms during transient network blips, on-demand raw repository parsing saturates HTTP sockets under load, and synchronous coupling to external HR directories causes cascading portal outages."
    )
    add_runin_body(
        doc,
        "Project goal: ",
        "Design, implement and evaluate an autonomous, self-healing service catalogue (Continuum / CLOUD-96) that derives entities from raw Kubernetes manifests and Git commit logs with malformed-input quarantine (O2), detects decommissioned ghost services via multi-signal runtime triangulation (O3), verifies owners through a circuit-broken TTL-cached directory client with ranked successor recommendations and fail-closed UNKNOWN banners (O4), and passes independent acceptance benchmarks on a frozen SHA-256-sealed partition (O5)."
    )

    add_section_heading(doc, "1.5", "Scope, assumptions and constraints")
    add_body(
        doc,
        "In scope are: regex-based extraction of Kubernetes Deployment manifests, Backstage catalog-info.yaml descriptors and .gitlog histories; quarantine isolation for malformed manifests; multi-signal ghost detection across healthy pods, ingress QPS and tier commit age; circuit-broken directory verification with successor ranking; SQLite materialisation; a decoupled React/TypeScript operator portal; a deterministic dual-partition testbed; and negative/acceptance verification suites."
    )
    add_body(
        doc,
        "Out of scope are: live production Kubernetes API writebacks, production SSO/RBAC enforcement, SOC2/FedRAMP security certification, real human user studies and multi-node high-availability database clustering. Key constraints include strict zero-leakage separation between the development partition (Seed 101) and frozen acceptance partition (Seed 999), local SQLite single-file storage and a single-vCPU, 512 MB memory verification envelope."
    )

    add_section_heading(doc, "1.6", "O1\u2013O5 objectives and measurable criteria")
    for oid, desc in [
        ("O1 \u2013 ", "Problem validation and architectural freeze: validate catalogue decay over 180 simulated days and freeze requirements (docs/requirements.md), system boundaries (docs/charter.md), ADRs (ADR-001..003), risk register and evaluation rubrics (v1.2)."),
        ("O2 \u2013 ", "Reference derivation pipeline: construct software catalogue entities from raw Kubernetes manifests, catalog-info.yaml and Git logs with SQLite quarantine isolation for malformed inputs (FR-1, FR-2)."),
        ("O3 \u2013 ", "Stale and ghost service detection: detect decommissioned or unmaintained services by triangulating healthy pod replicas, ingress HTTP QPS, heartbeat probes and tier commit-age SLAs while rejecting transient probe flapping (FR-3)."),
        ("O4 \u2013 ", "Ownership verification and integrated system: verify owners against an HR/LDAP directory via 300 s TTL cache, 2.0 s timeout and 3-strike circuit breaker (30 s half-open), rank active Git/team-lead successors, serve fail-closed UNKNOWN banners and integrate SQLite + React/TypeScript UI (FR-4..FR-7)."),
        ("O5 \u2013 ", "Independent acceptance evaluation: verify KPI-1..KPI-6, AC-1..AC-4 and NT-1..NT-5 (+ NT-X1, NT-X2) on the frozen Seed 999 acceptance partition (60 services, 25 engineers, 8 teams, 180 days, 1,560 observations) with cluster bootstrap CI, 5-seed robustness, 250-event fault campaign and live HTTP socket load tests."),
    ]:
        add_runin_body(doc, oid, desc, space_after=4.0)

    add_section_heading(doc, "1.7", "Technical outcome versus real-world impact")
    add_body(
        doc,
        "The demonstrated technical outcome is a working full-stack software prototype and reproducible verification harness. Measured evidence establishes accuracy improvement over the O2 heartbeat baseline, resilience across designed and most unexpected faults, and low-latency socket serving under 50 req/s load. Because evaluations used synthetic datasets and a mock directory on a single host without human user studies or enterprise deployment, real-world organisational MTTR savings and adoption remain prospective benefits rather than measured impact."
    )

    add_section_heading(doc, "1.8", "Sustainable Development Goal linkage")
    add_body(
        doc,
        "The project aligns thematically with UN Sustainable Development Goal 9 (Industry, Innovation and Infrastructure: resilient, maintainable software infrastructure) and Goal 12 (Responsible Consumption and Production: identifying and retiring idle \u201cghost\u201d compute services). No indicator-level SDG outcome or energy reduction was measured; the linkage is recorded strictly as thematic alignment."
    )

    add_section_heading(doc, "1.9", "Feasibility, ethics and safety boundary")
    add_body(
        doc,
        "All datasets, employee identities (e.g., alex.vance@example.org) and repository histories are synthetically generated using deterministic seeds, avoiding any exposure of real personal or proprietary enterprise data. A key safety and privacy boundary observed during this audit is that the current REST API lacks authentication enforcement on POST /ingest and POST /admin/inject-fault, and EntityModal.tsx\u2019s \u201cFix Owner\u201d button is a client-side alert() stub; therefore, the prototype must not be exposed on untrusted networks without adding access control and audit persistence."
    )

    add_section_heading(doc, "1.10", "Report organisation")
    add_body(
        doc,
        "Chapter 2 reviews related literature and defines the research gap. Chapter 3 specifies functional, quality, data, API and security requirements alongside the acceptance matrix. Chapter 4 presents architectural alternatives, data flows, entity-relationship models and ADRs. Chapter 5 documents the implementation across portal, backend, engines and testbed. Chapter 6 reports verification tests, live portal captures, security posture and known defects. Chapter 7 analyses empirical KPI, ablation and build results. Chapter 8 evaluates outcomes, sustainability and translation pathways. Chapter 9 synthesises project execution, gates and contributions. Chapter 10 concludes with limitations and future recommendations."
    )

    # ==================== CHAPTER 2 ====================
    add_chapter_title(doc, 2, "LITERATURE REVIEW, EXISTING SOLUTIONS AND IDENTIFIED GAP")

    add_section_heading(doc, "2.1", "Review approach and evidence boundary")
    add_body(
        doc,
        "The literature survey covers peer-reviewed empirical software engineering studies, distributed resilience monographs, official platform specifications (Backstage and Kubernetes) and statistical evaluation methods cited in the project documentation. Every bibliographic entry in References [1]\u2013[12] was cross-checked for real publication metadata, authors, venues and identifiers. No formal PRISMA screening protocol or database exclusion count was recorded in the repository; those counts are not invented here."
    )

    add_section_heading(doc, "2.2", "Internal developer portals and service catalogues")
    add_body(
        doc,
        "Spotify Backstage, a CNCF project, defines the industry-standard data model for internal developer portals using declarative YAML descriptors (catalog-info.yaml under apiVersion backstage.io/v1alpha1) [1]. Backstage processors ingest registered repository locations and track ownership via spec.owner. However, Backstage\u2019s core catalogue lifecycle relies on manual repository pull requests to update ownership and removes entities only when a location URL fails or returns HTTP 404 [1]. Consequently, retired microservices whose deployment descriptors remain in Git persist as ghost entries, and departed engineers remain listed until manually edited."
    )

    add_section_heading(doc, "2.3", "Microservice architectural decay and ownership attribution")
    add_body(
        doc,
        "Industrial studies show that microservice decomposition shifts complexity into operational governance and metadata drift. de Toledo et al. [2], [3] analysed enterprise microservice architectures (16 architectural technical debt issues across 7 companies in their 2021 multiple-case study) and demonstrated that outdated service registries and unclear service boundaries impose compounding maintenance \u201cinterest\u201d. Taibi and Lenarduzzi [4] interviewed 72 practitioners to define 11 microservice bad smells, while Soldani et al. [5] synthesised 51 studies confirming day-two discovery and organisational alignment challenges."
    )
    add_body(
        doc,
        "On the human-factor side, Bird et al. [6] demonstrated in large commercial codebases (Windows Vista and Windows 7) that components lacking concentrated, active ownership exhibit higher pre- and post-release failure rates. To recover accurate ownership signals automatically from version control, Avelino et al. [7] introduced a Degree-of-Authorship heuristic mined from Git logs across 133 GitHub repositories, showing that 65% of studied projects had a Truck Factor of 2 or less. Continuum operationalises this principle by mining .gitlog contributor counts for primary owner fallback and ranked successor suggestions."
    )

    add_section_heading(doc, "2.4", "Resilience patterns: circuit breakers and runtime probes")
    add_body(
        doc,
        "When an internal catalogue verifies owners against an external corporate directory, network stalls or directory blackouts can cascade into portal downtime. Nygard [8] formalised the Circuit Breaker stability pattern (Closed, Open fail-fast, Half-Open probing) to isolate failing remote calls. Mendon\u00e7a et al. [9] modelled Retry and Circuit Breaker interactions with Continuous-Time Markov Chains, quantifying how failure thresholds and cooldown intervals govern availability and tail latency. At the runtime orchestrator layer, Kubernetes documentation [10] distinguishes Liveness, Readiness and Startup probes and notes that transient probe blips can trigger noisy state transitions unless corroborated—motivating Continuum\u2019s triangulation across pod counts and HTTP ingress QPS."
    )

    add_section_heading(doc, "2.5", "Evaluation methodology: inter-rater reliability and cluster bootstrap")
    add_body(
        doc,
        "Evaluating subjective quality rubrics (KPI-1 and KPI-3) across multiple evaluators requires chance-corrected agreement rather than raw percentage overlap; Cohen [11] established the kappa coefficient used in acceptance/raters/kappa_calculator.py with an acceptance threshold of kappa >= 0.85. Furthermore, longitudinal simulation across 60 services over 26 weekly snapshots yields 1,560 observations that are correlated within each service. Cameron, Gelbach and Miller [12] showed that ignoring within-cluster correlation artificially narrows confidence intervals; Continuum therefore applies cluster bootstrap resampling over the 60 independent service clusters (1,000 iterations) rather than treating weekly frames as independent trials."
    )

    add_section_heading(doc, "2.6", "Comparison of approaches")
    add_styled_table(
        doc,
        headers=["Approach / Work", "Year", "Primary Mechanism", "Strengths", "Identified Gap for CLOUD-96"],
        rows=[
            ["Spotify Backstage [1]", "2024\u20132026", "GitOps catalog-info.yaml & processors", "Standardised schema, extensible plugins", "Static spec.owner decays; no ingress/pod ghost triangulation or HR circuit breaker"],
            ["de Toledo et al. [2], [3]; Taibi [4]; Soldani [5]", "2018\u20132021", "ATD & microservice smell taxonomies", "Quantifies registry drift & governance debt", "Analytical studies; no executable self-healing portal implementation"],
            ["Bird et al. [6]; Avelino et al. [7]", "2011, 2016", "Git authorship & Truck Factor mining", "Automated maintainer ranking from commits", "Offline repo metrics only; no HR departure lookup or runtime pod/traffic checks"],
            ["Nygard [8]; Mendon\u00e7a et al. [9]; K8s Probes [10]", "2007\u20132026", "Circuit breakers & container probes", "Prevents cascading stalls; native health checks", "Patterns in isolation; require domain fallback (UNKNOWN) and traffic corroboration"],
            ["Legacy SODS Prototype (src/)", "2026", "Static JSON + GradientBoostingClassifier", "Demonstrated initial classification concept", "Gap audit found 100% train/test overlap, label leakage, no raw derivation or UI"],
            ["Continuum (CLOUD-96)", "2026", "O2 regex derive + O3 pod/QPS + O4 breaker", "17.8/16.0 ms p95, quarantine, successor rank", "Synthetic evaluation; TS build & secondary route gaps documented openly"],
        ],
        col_widths_mm=[30.0, 16.0, 32.0, 32.0, 38.0],
        caption="Table 1. Comparison of service catalogue and staleness-detection approaches.",
        font_pt=8.8,
    )

    add_section_heading(doc, "2.7", "Research gap")
    add_body(
        doc,
        "No inspected prior work or repository baseline unified raw infrastructure/Git manifest derivation with malformed-input quarantine, corroborating runtime pod and ingress-traffic ghost detection, circuit-broken HR/LDAP ownership verification with ranked successor attribution, sub-50 ms materialised REST serving, and leak-free dual-partition longitudinal evaluation. Bridging these five requirements in one verifiable system defines the engineering gap addressed by CLOUD-96."
    )

    add_section_heading(doc, "2.8", "Positioning and design consequences")
    add_body(
        doc,
        "Positioned as a Backstage-compatible operational intelligence layer rather than a replacement for source-code hosting, Continuum adopts four design consequences: (1) isolate O2 derivation from O3/O4 runtime checks behind clean interfaces (ADR-002); (2) replace leaky tabular machine learning with deterministic multi-signal triangulation; (3) fail closed to explicit UNKNOWN states when external directory or telemetry signals drop out; and (4) enforce strict anti-leakage guards between development tuning (Seed 101) and frozen acceptance verification (Seed 999, ADR-003)."
    )

    # ==================== CHAPTER 3 ====================
    add_chapter_title(doc, 3, "REQUIREMENTS SPECIFICATION AND ACCEPTANCE CRITERIA")

    add_section_heading(doc, "3.1", "Actors and use cases")
    add_body(
        doc,
        "Four actors participate in CLOUD-96 workflows: Developer / On-Call Responder (searches services, filters staleness states and inspects signal reasons and successor recommendations before paging or integrating); Platform Operator (triggers reconciliation ingestion via POST /ingest, monitors quarantined manifests and reviews orphaned services); Portal Administrator (switches to admin role to simulate directory circuit-break or recovery events); and External HR/LDAP Directory (answers GET /users/{email} queries with ACTIVE, DEPARTED, TRANSFERRED or HTTP 404 responses)."
    )

    add_section_heading(doc, "3.2", "Functional requirements")
    add_body(
        doc,
        "REQ-F01 (FR-1 Ingestion and Quality Gates): The system shall ingest raw Kubernetes Deployment descriptors (*-deployment.yaml), Backstage catalog-info.yaml files, Git logs (*.gitlog) and 180-day telemetry JSON, validating syntax and required metadata.name while quarantining malformed descriptors into quarantine_records without aborting the ingestion batch. "
        "REQ-F02 (FR-2 Reproducible O2 Baseline): The system shall expose deterministic O2 derivation (/o2/entities, /o2-cached/entities and Deriver.derive()) from raw manifests and Git logs as an unpolluted baseline comparison target."
    )
    add_body(
        doc,
        "REQ-F03 (FR-3 Independent O3 Subsystem): The StaleServiceDetector shall evaluate healthy pod counts, HTTP ingress QPS (<= 0.05 QPS cutoff), heartbeat status and tier commit age (> 90 days for TIER-3) independently of ownership checks, outputting STALE, ACTIVE or UNKNOWN with calibrated confidence and human-readable reasons. "
        "REQ-F04 (FR-4 O4 Ownership Verification): The DirectoryClient and OwnershipChecker shall verify primary owners over HTTP with a 2.0 s timeout, 300 s TTL cache and 3-strike circuit breaker (30 s half-open), flagging DEPARTED or TRANSFERRED owners as ORPHANED and ranking Git-contributor or team-lead successors."
    )
    add_body(
        doc,
        "REQ-F05 (FR-5 Core Catalogue API and Schema): The FastAPI router shall serve /entities, /entities/{entity_id}, /entities/{entity_id}/evidence, /ingest, /health, /ready, /metrics, /o2/entities, /o2-cached/entities and /admin/inject-fault, guaranteeing staleness_state, confidence and last_verified on every entity response; note that /people, /teams and /config listed in docs/requirements.md remain unimplemented in router.py. "
        "REQ-F06 (FR-6 Complete Operable System): The platform shall decouple the FastAPI backend, React 18 TypeScript SPA frontend and standalone testbed simulator/mock directory. "
        "REQ-F07 (FR-7 Degraded Mode and Recovery): Upon directory circuit break or probe blackout, /health shall report degraded status and unverified owners shall fail closed to UNKNOWN with an operator warning banner until recovery."
    )

    add_section_heading(doc, "3.3", "Quality requirements and acceptance criteria")
    add_body(
        doc,
        "Six quantitative KPIs and five formal SLOs govern acceptance (docs/requirements.md and docs/slo.md): KPI-1 (Stale Entries Detected Rubric v1.2) >= 80.0 and >= O2 + 5.0 points (provisional automated pre-score pending two human raters with Cohen\u2019s kappa >= 0.85); KPI-2 (180-day Catalogue Accuracy across 26 weekly snapshots, 1,560 observations) >= O2 + 3.0 pp with 95% cluster bootstrap CI over 60 services and 5-seed robustness; KPI-3 (Manual Upkeep Required Rubric v1.2) >= 80.0, < 100.0 (anti-ceiling check) and >= O2 + 5.0 points (provisional); KPI-4 (Fault Recovery Rate across >= 200 events) >= O2 + 3.0 pp; KPI-5 (Error Rate at 50 req/s open-loop load for 60 s) <= 0.80 x O2 error rate (or <= 1% on tie); and KPI-6 (Socket Latency p95 over >= 30 monotonic trials) <= 0.80 x O2-raw p95. Target SLOs specify >= 99.5% availability (SLO-01), <= 50.0 ms p95 latency at 50 req/s (SLO-02), <= 15.0 s recovery time (SLO-03), 100% ingest idempotency (SLO-04) and >= 90.0% ghost accuracy (SLO-05)."
    )

    add_section_heading(doc, "3.4", "Data requirements")
    add_body(
        doc,
        "Persisted catalogue entities require primary key id, name, namespace, kind, tier, team, owner_ref, owner_status, suggested_successor, successor_reason, lifecycle, docs_url, source_url, timestamps (first_seen, last_seen, last_verified), staleness_state, confidence and JSON evidence_summary. Supporting ORM tables cover EvidenceRecord (1-to-N child telemetry), Checkpoint (unique constraint on source_name, snapshot_id, content_hash), AuditEvent and QuarantineRecord."
    )

    add_section_heading(doc, "3.5", "API and interface requirements")
    add_body(
        doc,
        "The backend exposes an OpenAPI 3.1.0 schema at /openapi.json and interactive Swagger UI at /docs. All list, detail, ingestion and fault routes use JSON DTOs validated by Pydantic v2 schemas in backend/app/schemas/catalogue.py. One documented discrepancy is that GET /metrics returns a JSON-encoded string (content-type application/json) rather than Prometheus text/plain exposition format."
    )

    add_section_heading(doc, "3.6", "Security and privacy requirements")
    add_body(
        doc,
        "All database queries must use SQLAlchemy ORM parameterisation to avoid SQL injection, and manifest extraction must avoid unsafe YAML deserialisation. Settings define CLOUD96_API_KEY_SECRET and CLOUD96_ADMIN_API_KEY; however, current router handlers do not enforce token authentication or RBAC middleware, and CORS permits allow_origins=['*'], leaving production access control as an open hardening gap. All datasets use synthetic non-personal records."
    )

    add_section_heading(doc, "3.7", "Deployment and operational requirements")
    add_body(
        doc,
        "Local execution requires Python 3.11+ and Node.js 18+ running three processes: Mock Directory (:8001), FastAPI Uvicorn (:8000) and Vite React (:5173). Reproducibility artefacts include Makefile, requirements.txt, requirements.lock (with illustrative placeholder hashes noted inside the file) and docker/Dockerfile pinned to python:3.11.9-slim. Resource constraints specify 1 vCPU equivalent and 512 MB Python RAM."
    )

    add_section_heading(doc, "3.8", "Acceptance matrix")
    add_styled_table(
        doc,
        headers=["Objective", "Linked Requirements", "Acceptance Evidence", "Verified Result (2026-11-25)"],
        rows=[
            ["O1 Problem Validation & Freeze", "AC-4, NFR-5", "docs/problem-validation.md, charter.md, ADR-001..003, kpi-rubric.md", "Frozen docs present; stakeholder sign-off & kappa pending human agency"],
            ["O2 Reference Derivation", "FR-1, FR-2, NT-X1", "Deriver.derive(), /o2/entities, test_deriver_quarantines_malformed_yaml", "PASS (55 valid derived, 5 malformed quarantined on dev & acceptance)"],
            ["O3 Ghost Service Detector", "FR-3, NT-2, NT-3", "StaleServiceDetector.assess(), KPI-1/2/3, ablation/sensitivity", "PASS (100% acceptance ghosts flagged STALE at 0.99 conf; KPI-1/3 provisional)"],
            ["O4 Ownership & Integration", "FR-4..7, NT-1, NT-4..5, NT-X2", "DirectoryClient, router.py, React portal, Vitest, live 3-server checks", "PARTIAL (20/20 pytest & 2/2 Vitest pass; tsc build fails 8 TS6133; /people,/teams,/config missing)"],
            ["O5 Independent Acceptance", "AC-1..4, KPI-1..6, NFR-1..5", "Seed 999 (SHA-256 verified), bootstrap CI, 250 faults, 50 QPS live load", f"PASS on all 6 KPIs (KPI-2 {k2['kpi2_accuracy_percent']:.2f}%, KPI-4 {k4['final_system_percent']:.2f}%, KPI-5 0.00%, KPI-6 {k6_live['final_system']['latency_p95_ms']:.1f} ms)"],
        ],
        col_widths_mm=[30.0, 28.0, 44.0, 46.0],
        caption="Table 2. Objective-to-requirement-to-evidence acceptance matrix.",
        font_pt=8.8,
    )

    # ==================== CHAPTER 4 ====================
    add_chapter_title(doc, 4, "SYSTEM ARCHITECTURE, DATA DESIGN AND ENGINEERING DECISIONS")

    add_section_heading(doc, "4.1", "Architecture alternatives")
    add_body(
        doc,
        "Four architectural alternatives were evaluated prior to implementation (docs/adr/ADR-001 and ADR-002): (1) static GitOps declarations (default Backstage), rejected because manual upkeep fails to detect retired pods or departed staff; (2) un-materialised rule/heartbeat polling (O2-raw), rejected as the final solution because transient probe blips trigger false alarms and per-request disk parsing causes 62.0\u201382.25 ms p95 latency and socket saturation at 50 req/s; (3) supervised tabular ML (legacy src/o3_design/detector.py), rejected after the gap audit exposed 100% train/test overlap and direct label leakage on 10 synthetic rows; and (4) live cluster-coupled derivation (ADR-002 Approach B), rejected for O2 to preserve offline portability and clean separation from O3 runtime signals."
    )

    add_section_heading(doc, "4.2", "Context and component architecture")
    add_body(
        doc,
        "Continuum adopts a decoupled three-layer architecture (Figure 1). The Presentation Layer (frontend/) hosts a React 18 TypeScript SPA communicating solely via HTTP/JSON REST with the FastAPI Core Platform Engine (backend/app/). Inside the backend, router.py coordinates the O2 Derivation Engine, O3 Ghost Service Detector and O4 Ownership Checker, persisting materialised entity states and quarantined file logs in SQLite (cloud96.db). External and testbed data sources supply Kubernetes manifests, Git logs, 180-day telemetry and HTTP directory responses."
    )
    add_figure(doc, ASSETS_DIR / "fig01_system_architecture.png", "Figure 1. High-level context and component architecture of Continuum (CLOUD-96).")

    add_section_heading(doc, "4.3", "Data flow and ingestion workflow")
    add_body(
        doc,
        "As shown in Figure 2, raw *-deployment.yaml and *-catalog-info.yaml descriptors and *.gitlog files enter P1 (O2 Derivation & Quality Gate), which routes malformed syntax to D1 (quarantine_records) and passes valid DerivedEntity records to P4 (State Reconciliation). Concurrently, P2 evaluates each service\u2019s telemetry observation for the requested simulation day and P3 verifies owner status against the HR/LDAP directory via cache and circuit breaker. P4 merges O3 and O4 outcomes and upserts rows into D2 (entities), from which P5 serves indexed low-latency reads."
    )
    add_figure(doc, ASSETS_DIR / "fig03_data_flow_dfd.png", "Figure 2. Level-1 Data Flow Diagram for ingestion, quarantine, triangulation and serving.")

    add_section_heading(doc, "4.4", "Stale-service triangulation and degraded-mode design")
    add_body(
        doc,
        "Figure 3 illustrates the decision logic executed during POST /ingest?day_index=D. Quality gates reject files containing invalid_indent, missing_brace or missing metadata.name into quarantine_records. For valid services, O3 flags STALE (confidence 0.99) when healthy_pods == 0 and ingress_qps <= 0.05, or STALE (confidence 0.82) when a TIER-3 service exceeds 90 days since last commit; active pods (> 0) or traffic (> 0.05 QPS) override transient heartbeat dropouts as ACTIVE (confidence 0.96). During O4 verification, three consecutive directory timeouts or 5xx failures open the circuit breaker, failing closed to owner_status = UNKNOWN and final_state = UNKNOWN until half-open recovery succeeds after 30 s."
    )
    add_figure(doc, ASSETS_DIR / "fig04_ingestion_workflow.png", "Figure 3. Reconciliation, stale-service triangulation and degraded-mode workflow.")

    add_section_heading(doc, "4.5", "End-to-end sequence")
    add_body(
        doc,
        "Figure 4 traces the synchronous and asynchronous interaction sequence during a reconciliation call and portal refresh. Because DirectoryClient.verify_owner runs asynchronously with a 2.0 s HTTPX timeout, opening the circuit after three failures protects the remainder of the 55-service ingestion batch from blocking on dead sockets."
    )
    add_figure(doc, ASSETS_DIR / "fig05_sequence_diagram.png", "Figure 4. End-to-end sequence for ingestion, circuit-breaker protection and inspection.")

    add_section_heading(doc, "4.6", "Database entity-relationship design")
    add_body(
        doc,
        "Figure 5 and Table 3 summarise the five relational ORM tables defined in backend/app/models/domain.py. While all five tables are created in cloud96.db, live inspection confirmed that POST /ingest populates entities and quarantine_records, whereas evidences and audit_events remain unpopulated (0 rows) and checkpoints is exercised only by test_negative_suite.py (13 rows)."
    )
    add_figure(doc, ASSETS_DIR / "fig06_database_er_diagram.png", "Figure 5. Relational entity-relationship schema of cloud96.db.")
    add_styled_table(
        doc,
        headers=["Table", "ORM Class", "Key & Constraints", "Observed Role in cloud96.db"],
        rows=[
            ["entities", "Entity", "PK: id (String(64)); idx: team, owner_ref, staleness_state", "Materialised catalogue state, owner status, successor & evidence_summary (55 rows)"],
            ["evidences", "EvidenceRecord", "PK: id; FK: entity_id -> entities.id (cascade)", "Defined for per-signal provenance; 0 rows written by current /ingest"],
            ["checkpoints", "Checkpoint", "PK: id; UQ: (source_name, snapshot_id, content_hash)", "Idempotency checkpoint table tested by NT-4 (13 rows); not written by /ingest"],
            ["audit_events", "AuditEvent", "PK: id; idx: entity_id", "Transition audit schema; 0 rows written by current /ingest"],
            ["quarantine_records", "QuarantineRecord", "PK: id", "Malformed YAML quarantine log; appended per /ingest without deduplication"],
        ],
        col_widths_mm=[28.0, 26.0, 44.0, 50.0],
        caption="Table 3. Implemented relational tables in backend/app/models/domain.py.",
        font_pt=8.8,
    )

    add_section_heading(doc, "4.7", "Trust boundaries, security architecture and deployment")
    add_body(
        doc,
        "Trust boundaries separate the browser client, the FastAPI backend, local SQLite persistence, read-only Git/manifest inputs and the external HTTP directory (Figure 6). The backend treats external inputs as untrusted at the syntax boundary (quarantining malformed files without YAML code execution) and treats the HR directory as unreliable (bounding timeouts at 2.0 s and failing closed via circuit breaker). Deployment targets a 1 vCPU, 512 MB RAM envelope, with optional containerisation in docker/Dockerfile."
    )
    add_figure(doc, ASSETS_DIR / "fig07_deployment_architecture.png", "Figure 6. Runtime deployment and reproducible verification architecture.")

    add_section_heading(doc, "4.8", "Architecture decisions and trade-offs")
    add_body(
        doc,
        "Three frozen Architecture Decision Records govern the system: ADR-001 selects Python 3.11+/FastAPI/SQLAlchemy 2.x/SQLite paired with React 18/Vite/TypeScript/Tailwind for rapid iteration and deterministic single-node evaluation; ADR-002 selects static filesystem parsing (Approach A) over live Kubernetes API coupling for the O2 baseline to guarantee cold-start portability and clean separation from O3 runtime telemetry; and ADR-003 mandates independent seeded partitions (Seed 101 dev vs SHA-256-sealed Seed 999 acceptance) enforced by automated anti-leakage CI checks. Note that ADR-003 and Makefile still mention Seed 202 as the initial acceptance seed prior to the final Seed 999 freeze."
    )

    # ==================== CHAPTER 5 ====================
    add_chapter_title(doc, 5, "SYSTEM IMPLEMENTATION, INTEGRATION AND DEPLOYMENT")

    add_section_heading(doc, "5.1", "Implementation overview and repository structure")
    add_body(
        doc,
        "The repository separates production backend code (backend/app/), React frontend (frontend/src/), synthetic data and fault testbed (testbed/), partition-isolated fixtures (fixtures/dev/ and frozen fixtures/acceptance/), and independent acceptance/negative suites (acceptance/ and tests/), while isolating the superseded legacy prototype in src/ and archive/legacy-prototype/ (Figure 7)."
    )
    add_figure(doc, ASSETS_DIR / "fig02_component_architecture.png", "Figure 7. Repository component and verification boundary layout.")

    add_styled_table(
        doc,
        headers=["Layer", "Technology", "Manifest / Observed Version", "Implemented Role"],
        rows=[
            ["Backend Runtime", "Python", "3.11+ req. (verified 3.12.10; Docker 3.11.9-slim)", "Core API, engines, testbed & acceptance"],
            ["API & Validation", "FastAPI, Uvicorn, Pydantic", "0.165.0, 0.54.0, 2.14.4 (settings 2.16.3)", "REST router, OpenAPI 3.1.0 & BaseSettings"],
            ["Persistence & HTTP", "SQLAlchemy, SQLite, HTTPX", "SQLAlchemy 2.1.9, HTTPX 0.28.1, AnyIO 4.16.0", "ORM models (cloud96.db) & async dir client"],
            ["Frontend Portal", "React, TypeScript, Vite, Tailwind", "React ^18.3.1, TS ^5.4.5, Vite ^5.2.11 (Node v22.12.0)", "Decoupled light-mode SPA dashboard"],
            ["QA & Analysis", "Pytest, Vitest, Playwright, Ruff, Mypy", "pytest 9.2.0, vitest 1.6.1, playwright 1.65.1, ruff 0.17.6, mypy 2.4.1", "Unit, negative, acceptance, lint & type checks"],
        ],
        col_widths_mm=[28.0, 34.0, 46.0, 40.0],
        caption="Table 4. Verified technology stack and observed runtime versions.",
        font_pt=8.8,
    )

    add_section_heading(doc, "5.2", "Operator web portal (React/TypeScript)")
    add_body(
        doc,
        "The frontend SPA (frontend/src/App.tsx) manages search, staleness-state filtering, tier filtering, role selection (viewer, operator, admin), active navigation tab and entity modal state, polling GET /entities?limit=100 and GET /health. Sidebar.tsx renders navigation badges for ORPHANED and STALE counts plus an external link to /docs. Header.tsx exposes the live SYSTEM: HEALTHY / DEGRADED badge, operator \u201cTrigger Reconcile Run\u201d (POST /ingest?day_index=179) and admin-only fault controls. MetricsBar.tsx summarises entity totals and circuit-breaker status; CatalogueTable.tsx renders searchable rows with confidence bars; and EntityModal.tsx displays ownership status, successor recommendations and signal reasons."
    )

    add_section_heading(doc, "5.3", "Backend API and persistence")
    add_body(
        doc,
        "backend/app/main.py exports the FastAPI application defined in backend/app/api/v1/router.py, which registers 10 application endpoints (/health, /ready, /metrics, /entities, /entities/{entity_id}, /entities/{entity_id}/evidence, /o2/entities, /o2-cached/entities, /ingest, /admin/inject-fault) plus FastAPI\u2019s 4 built-in schema/docs routes (/openapi.json, /docs, /docs/oauth2-redirect, /redoc). Configuration uses pydantic-settings with the CLOUD96_ prefix (backend/app/core/config.py). Table 5 summarises actual completion status across features."
    )
    add_styled_table(
        doc,
        headers=["Feature / Component", "Status", "Observed Implementation Evidence & Gaps"],
        rows=[
            ["O2 Derivation & Quarantine", "Completed", "Deriver.derive() parses K8s YAMLs, git logs & catalog-info; quarantines invalid syntax"],
            ["O3 Ghost Triangulation", "Completed (Stateless)", "StaleServiceDetector.assess() checks pods, QPS & tier age; docstring mentions 3-day window, implemented stateless per call"],
            ["O4 Circuit Breaker & Successor", "Completed", "DirectoryClient implements 300 s cache, 2.0 s timeout, 3-strike breaker, 30 s half-open & Git/team-lead successor"],
            ["Core API (10 app routes)", "Completed (with defects)", "/metrics returns JSON string instead of text/plain; /people, /teams, /config unimplemented"],
            ["Audit & Evidence Persistence", "Partially Implemented", "Tables exist in domain.py, but /ingest leaves evidences & audit_events empty (0 rows) and does not deduplicate quarantines"],
            ["EntityModal Fix Owner & Telemetry", "Partially Implemented", "'Fix Owner' button raises client alert() stub without backend PATCH; pod/QPS/probe cards render static values from isGhost"],
            ["Strict TypeScript Build", "Failing (Defect)", "npm run build fails tsc with 8 TS6133 unused-import/variable errors in App.tsx and EntityModal.tsx"],
        ],
        col_widths_mm=[38.0, 28.0, 82.0],
        caption="Table 5. Implementation completion status across CLOUD-96 features.",
        font_pt=8.8,
    )

    add_section_heading(doc, "5.4", "Reference derivation, staleness detection and ownership verification")
    add_body(
        doc,
        "In backend/app/derivation/deriver.py, Deriver.derive() scans *-deployment.yaml using regular expressions so malformed files never crash a YAML parser; files with invalid_indent, missing_brace or missing metadata.name are recorded in quarantine_records. Valid entities are enriched from <id>.gitlog (aggregating author commit counts to set dominant fallback owner and secondary_owners) and <id>-catalog-info.yaml. In backend/app/staleness/detector.py, StaleServiceDetector.assess() flags zero-pod/zero-QPS ghosts at 0.99 confidence and stale TIER-3 services (> 90 d) at 0.82 confidence while keeping active-pod/traffic services ACTIVE at 0.96 confidence even when heartbeat probes flap. In backend/app/ownership/checker.py, OwnershipChecker maps directory responses into VALID, DEPARTED, TRANSFERRED or fail-closed UNKNOWN states."
    )

    add_section_heading(doc, "5.5", "Testbed simulator and acceptance harness")
    add_body(
        doc,
        "testbed/generator/hardened_generator.py deterministically builds a 180-day enterprise estate (60 services across 8 teams, 25 engineers, 180 daily telemetry frames, 26 weekly ground-truth snapshots) injecting ~20% departures, ~15% transfers, ~25% ghost teardowns, ~8% malformed YAMLs, ~10% truncated git logs, ~10% renames and ~15% flapping probes. testbed/mock_directory/service.py serves HTTP user/group lookups on port 8001 with fault-injection middleware (note: load_directory_data() must be invoked at startup so _employees is populated). acceptance/ houses Frozen Rubric v1.2 scorers (kpi1, kpi3), cluster bootstrap (kpi2), 250-event fault campaign (kpi4), real socket load/latency runners (kpi5, kpi6) and negative tests."
    )

    add_section_heading(doc, "5.6", "Build, containerisation and release")
    add_body(
        doc,
        "Repository state during this audit is branch master at commit 1939105 (preceded by f8e3627, fc5b36d and dbc6f96). docker/Dockerfile specifies python:3.11.9-slim with pip install --require-hashes -r requirements.lock and CMD [\"make\", \"clean-rebuild\"]; however, requirements.lock carries a comment noting its SHA-256 hashes are illustrative placeholders, and Docker daemon execution was not performed here. No release tag was created or pushed."
    )

    # ==================== CHAPTER 6 ====================
    add_chapter_title(doc, 6, "VERIFICATION, VALIDATION, SECURITY AND OPERATIONAL RELIABILITY")

    add_section_heading(doc, "6.1", "Verification strategy")
    add_body(
        doc,
        "Verification combined automated test suites, static code analysis, live three-service integration smoke tests, fresh acceptance-runner execution and direct browser verification. All checks were executed against the repository as-is without modifying application source code."
    )

    add_section_heading(doc, "6.2", "Unit and component tests")
    add_body(
        doc,
        "The 4 backend unit tests (backend/tests/unit/test_backend_core.py) passed 4/4, confirming malformed YAML quarantine, O3 ghost triangulation and flapping-probe immunity, O4 departed-owner successor recommendation, and REST /ingest -> /health -> /entities schema compliance. On the frontend, Vitest (frontend/tests/components.test.tsx) passed 2/2 component tests in 82 ms (total run 9.02 s), verifying MetricsBar counts and CatalogueTable rendering. Separately, 4 legacy prototype test files passed 38/38 with 4 scikit-learn warnings, while legacy tests/test_o2_derivation.py failed collection with ModuleNotFoundError: No module named 'src.simulator'."
    )

    add_section_heading(doc, "6.3", "Acceptance, negative and leakage-guard tests")
    add_body(
        doc,
        "Anti-leakage tests (tests/test_leakage_guard.py) passed 3/3, verifying zero references to fixtures/acceptance or ground_truth_oracle in backend/ or src/, exact SHA-256 match (721A9C00...DBBA) on fixtures/acceptance/ground_truth_oracle.json, and bit-for-bit determinism for Seed 999. The acceptance runner (6/6) and negative test suite (7/7) brought the primary suite total to 20/20 passed in 33.42 s. Table 6 summarises the negative and resilience test cases."
    )
    add_styled_table(
        doc,
        headers=["Test ID", "Trigger / Fault Condition", "Verified Safe Behaviour", "Status"],
        rows=[
            ["NT-1", "Owners listed as DEPARTED in acceptance directory", "Services flagged with departed status & successor logic verified", "PASS"],
            ["NT-2", "Retired ghost services (pods=0, qps=0) across acceptance", "100% of acceptance ghost services flagged STALE (conf >= 0.95)", "PASS"],
            ["NT-3", "Developer queries abandoned service", "Explicit stale reasons & confidence emitted to avoid double lookup", "PASS"],
            ["NT-4", "Duplicate Checkpoint insertion after partial failure", "UniqueConstraint raises integrity error, preventing duplicate commits", "PASS"],
            ["NT-5", "Repeated Deriver.derive() replay", "Identical unique entity ID lists with zero duplicate entities", "PASS"],
            ["NT-X1", "Malformed YAML manifests in acceptance partition", "Invalid descriptors quarantined cleanly without pipeline crash", "PASS"],
            ["NT-X2", "Three consecutive directory failures", "DirectoryClient opens circuit breaker (_circuit_open == True)", "PASS"],
        ],
        col_widths_mm=[18.0, 48.0, 62.0, 20.0],
        caption="Table 6. Negative and resilience test suite verification (NT-1..5, NT-X1..2).",
        font_pt=8.8,
    )

    add_section_heading(doc, "6.4", "Live API and portal verification")
    add_body(
        doc,
        "Running python acceptance/kpi/run_e2e_screenshots.py failed because Playwright\u2019s bundled chromium_headless_shell-1255 binary is not installed in the local cache. To verify the live system without hiding that missing binary, all three services—Mock Directory (:8001 loaded with fixtures/dev/directory_export.json), FastAPI Backend (:8000) and Vite React Frontend (:5173)—were launched concurrently and driven using the system-installed Chrome browser. Across 15 live HTTP endpoint smoke checks, all returned expected 200/404 statuses, and POST /ingest?day_index=179 materialised 55 valid entities (21 ACTIVE, 27 STALE, 7 ORPHANED, 0 UNKNOWN) and 5 quarantined manifests."
    )
    add_figure(doc, EVIDENCE_DIR / "E-SHOT-004.png", "Figure 8. Live FastAPI OpenAPI (/docs) interface displaying implemented endpoints.", width_mm=138.0, max_height_mm=86.0)
    add_figure(doc, EVIDENCE_DIR / "E-SHOT-005.png", "Figure 9. Live React portal main catalogue view in healthy operational mode.", width_mm=138.0, max_height_mm=86.0)
    add_figure(doc, EVIDENCE_DIR / "E-SHOT-006.png", "Figure 10. Live EntityModal displaying transferred owner and ranked successor recommendation.", width_mm=138.0, max_height_mm=86.0)
    add_body(
        doc,
        "Stopping the Mock Directory (:8001) and re-running ingestion with a cold backend cache caused the 3-strike circuit breaker to open naturally: /health transitioned to status='degraded', mode='degraded-directory-down', directory_connected=false (27 STALE, 1 ORPHANED, 27 UNKNOWN), and the portal displayed the amber degraded-mode banner (Figure 11). Restarting :8001, issuing recovery and re-ingesting restored SYSTEM: HEALTHY with 21 ACTIVE, 27 STALE and 7 ORPHANED entities (Figure 12)."
    )
    add_figure(doc, EVIDENCE_DIR / "E-SHOT-007.png", "Figure 11. Live React portal fail-closed UNKNOWN degraded-mode banner after directory shutdown.", width_mm=138.0, max_height_mm=86.0)
    add_figure(doc, EVIDENCE_DIR / "E-SHOT-008.png", "Figure 12. Live React portal recovered to full-operational state after directory restart.", width_mm=138.0, max_height_mm=86.0)

    add_section_heading(doc, "6.5", "Security posture")
    add_body(
        doc,
        "SQLite persistence relies exclusively on SQLAlchemy ORM parameterised queries, mitigating SQL injection, and Deriver.derive() avoids arbitrary-object YAML deserialisation. However, the backend currently exposes POST /ingest and POST /admin/inject-fault without verifying API keys or JWT claims (despite secret fields defined in config.py), and configures permissive CORS (allow_origins=['*']). These controls must be enforced before any multi-user or network-exposed deployment."
    )

    add_section_heading(doc, "6.6", "Reliability and degraded-mode behaviour")
    add_body(
        doc,
        "Live fault testing confirmed that directory blackouts degrade reads gracefully into fail-closed UNKNOWN states with zero 5xx errors and automatic recovery once connectivity returns. Conversely, router.py\u2019s /ingest loads the full ~1.9 MB telemetry_180d.json per call, appends QuarantineRecord rows without deduplication on every replay, and leaves AuditEvent and EvidenceRecord unpopulated, creating storage growth and forensic auditability gaps under repeated runs."
    )

    add_section_heading(doc, "6.7", "Known defects and residual risks")
    add_styled_table(
        doc,
        headers=["Defect / Gap ID", "Observed Location & Evidence", "Severity & Operational Impact"],
        rows=[
            ["DEF-01 (TS Build Fail)", "frontend/: npm run build fails tsc with 8 TS6133 errors (App.tsx, EntityModal.tsx)", "High: blocks Vite production bundle compilation"],
            ["DEF-02 (Playwright Binary)", "ms-playwright cache missing chromium_headless_shell-1255", "Medium: blocks automated E2E suite (system Chrome used instead)"],
            ["DEF-03 (Mypy Errors)", "backend/app/api/v1/router.py: 13 SQLAlchemy Column assignment errors", "Medium: strict static type check fails on router.py"],
            ["DEF-04 (/metrics Format)", "router.py /metrics returns JSON-encoded string (application/json)", "Medium: Prometheus scrapers expect text/plain"],
            ["DEF-05 (Missing Routes)", "/people, /teams, /config listed in docs/requirements.md not in router.py", "Low-Medium: secondary FR-5 routes unimplemented"],
            ["DEF-06 (Unused ORM Tables)", "audit_events & evidences stay at 0 rows; quarantines append unboundedly", "Medium: limits transition history & grows DB on replays"],
            ["DEF-07 (UI Stubs)", "EntityModal 'Fix Owner' triggers alert(); pod/QPS cards static from isGhost", "Medium: owner reassignment does not persist to backend"],
            ["DEF-08 (Script Mismatch)", "o3_ablation_sensitivity.py & http_load_test.py contain hardcoded prose differing from JSON", "Medium: script text misstates computed ablation & load metrics"],
            ["DEF-09 (Legacy & Imports)", "tests/test_o2_derivation.py missing src.simulator; kpi2/rubric scripts need PYTHONPATH=.", "Low: affects legacy test collection & direct CLI invocation"],
        ],
        col_widths_mm=[32.0, 62.0, 54.0],
        caption="Table 7. Known defects, static analysis findings and residual risks.",
        font_pt=8.5,
    )

    # ==================== CHAPTER 7 ====================
    add_chapter_title(doc, 7, "RESULTS, PERFORMANCE EVALUATION AND DISCUSSION")

    add_section_heading(doc, "7.1", "Evaluation environment and dual-partition protocol")
    add_body(
        doc,
        "Fresh verification runs executed on 2026-11-25 on Windows 11 (10.0.26200, 12th Gen Intel Core i5-1240P, 12 cores / 16 logical processors, 15.68 GB RAM) with Python 3.12.10 and Node.js v22.12.0 at git commit 1939105. The development partition (fixtures/dev/, Seed 101) contains 60 services (11 ghosts, 5 malformed YAMLs, 6 truncated git logs, 6 flapping, 7 renamed) and 25 employees (17 ACTIVE, 3 DEPARTED, 5 TRANSFERRED). The frozen acceptance partition (fixtures/acceptance/, Seed 999, oracle SHA-256 721A9C00E47B9860B9E277F55CF6A10434E94606688A9C6922F6D74DADFDDBBA) contains 60 services (18 ghosts, 5 malformed, 8 truncated git logs, 11 flapping, 8 renamed) and 25 employees (19 ACTIVE, 4 DEPARTED, 2 TRANSFERRED) across 26 weekly snapshots (1,560 observations)."
    )

    add_section_heading(doc, "7.2", "Baselines and measured configurations")
    add_body(
        doc,
        "Three configurations were compared on identical inputs: (1) O2-raw (/o2/entities or pure heartbeat rule), which re-parses 60 manifests and 60 git logs per HTTP request and relies on raw heartbeat liveness; (2) O2-cached (/o2-cached/entities), which caches derived metadata in memory for 60 s without O3/O4 intelligence; and (3) CLOUD-96 Final (/entities), which serves SQLite-materialised O2+O3+O4 records with confidence scores, evidence summaries and circuit-broken directory status."
    )
    add_styled_table(
        doc,
        headers=["KPI ID", "Metric", "O2 Baseline", "CLOUD-96 Final", "Target Rule", "Fresh Run Status"],
        rows=[
            ["KPI-1", "Stale Entries Rubric (0\u2013100)", f"{k1['o2_baseline']:.2f}", f"{k1['kpi1_mean_score']:.2f}", ">= 80.0 & >= O2+5", f"PASS (+{k1['lift_points']:.2f}; provisional)"],
            ["KPI-2", "180-Day Accuracy (1,560 obs)", f"{k2['o2_baseline_percent']:.2f}%", f"{k2['kpi2_accuracy_percent']:.2f}%", ">= O2 + 3.0 pp", f"PASS (+{k2['lift_percentage_points']:.2f} pp; 95% CI [84.36, 88.40])"],
            ["KPI-3", "Manual Upkeep Rubric (0\u2013100)", f"{k3['o2_baseline']:.2f}", f"{k3['kpi3_mean_score']:.2f}", ">= 80.0 & < 100 & >= O2+5", f"PASS (+{k3['lift_points']:.2f}; provisional)"],
            ["KPI-4", "Fault Recovery (N=250, Seed 505)", f"{k4['o2_baseline_percent']:.2f}%", f"{k4['final_system_percent']:.2f}%", ">= O2 + 3.0 pp", f"PASS (+{k4['lift_percentage_points']:.2f} pp)"],
            ["KPI-5", "Error Rate @ 50 req/s (60 s)", f"{k5_live['o2_baseline']['error_rate']*100:.2f}% (fresh)\n78.60% (repo)", f"{k5_live['final_system']['error_rate']*100:.2f}%", "<= 0.80 x O2", f"PASS (0/3,000 vs {k5_live['o2_baseline']['requests_failed']}/3,000 failed)"],
            ["KPI-6", "Socket Latency p95 (35 trials)", f"{k6_live['o2_raw_baseline']['latency_p95_ms']:.1f} ms (fresh)\n82.25 ms (repo)", f"{k6_live['final_system']['latency_p95_ms']:.1f} ms (fresh)\n17.80 ms (repo)", f"<= {k6_live['specification_target_comparison']['ceiling_target_ms']:.1f} ms", f"PASS (-74.2% vs fresh O2-raw)"],
        ],
        col_widths_mm=[16.0, 34.0, 26.0, 26.0, 22.0, 24.0],
        caption="Table 8. Acceptance KPI scorecard on frozen Seed 999 simulation and live loopback tests.",
        font_pt=8.5,
    )

    add_section_heading(doc, "7.3", "Catalogue accuracy over time")
    add_body(
        doc,
        f"In simulation experiments on the frozen Seed 999 partition (1,560 synthetic weekly service observations; model output, not live cluster telemetry), CLOUD-96 achieved {k2['kpi2_accuracy_percent']:.2f}% accuracy compared with {k2['o2_baseline_percent']:.2f}% for the O2 heartbeat baseline (+{k2['lift_percentage_points']:.2f} pp). Resampling the 60 independent service clusters across 1,000 bootstrap iterations yielded a 95% confidence interval of [{k2['uncertainty_analysis']['cluster_bootstrap_ci_95_over_services'][0]:.2f}%, {k2['uncertainty_analysis']['cluster_bootstrap_ci_95_over_services'][1]:.2f}%]. Across five development iteration simulation seeds (202\u2013206), O2 averaged {k2['uncertainty_analysis']['development_seeds_spread (202-206)']['dev_seeds_o2_baseline_mean']:.2f}% and CLOUD-96 averaged {k2['uncertainty_analysis']['development_seeds_spread (202-206)']['dev_seeds_final_system_mean']:.2f}%, achieving positive lift on every seed (range +3.40 pp on Seed 206 to +11.54 pp on Seed 204; mean +6.42 pp), as illustrated in Figure 13."
    )
    add_figure(doc, ASSETS_DIR / "fig_kpi2_accuracy.png", "Figure 13. KPI-2 180-day catalogue accuracy across Seeds 202\u2013206 and frozen Seed 999 with 95% cluster bootstrap CI (simulation).", width_mm=138.0, max_height_mm=85.0)

    add_section_heading(doc, "7.4", "Fault-recovery campaign")
    add_body(
        doc,
        f"Re-running acceptance/kpi/fault_campaign.py in simulation mode (N = 250 randomized synthetic events, Seed 505) reproduced 77.20% overall recovery versus 32.00% for O2 (+45.20 pp). Across 122 designed fault events, CLOUD-96 recovered 100.00% versus O2\u2019s 51.64%; across 128 unexpected fault events, CLOUD-96 recovered 55.47% versus O2\u2019s 13.28%. Notably, docs/final-report.md and acceptance/report/validation_report.md report slightly different unexpected-category counts (e.g., 26/26/26/25/25 events vs actual Seed 505 counts of 28/37/33/13/17 in kpi4_recovery.json). Table 9 and Figure 14 report the exact freshly executed Seed 505 simulation counts."
    )
    k4_rows = []
    for cat, stats in k4["condition_wise_breakdown"].items():
        k4_rows.append([
            cat.replace("_", " ").title() + (" *" if stats["is_unexpected_fault"] else ""),
            str(stats["total_events"]),
            f"{stats['o2_recovery_percent']:.2f}%",
            f"{stats['final_recovery_percent']:.2f}%",
            f"+{stats['lift_pp']:.2f} pp" if stats["lift_pp"] > 0 else f"{stats['lift_pp']:.2f} pp",
        ])
    add_styled_table(
        doc,
        headers=["Fault Category (* = Unexpected)", "Events (n)", "O2 Recovery", "Final Recovery", "Lift"],
        rows=k4_rows,
        col_widths_mm=[58.0, 20.0, 22.0, 24.0, 24.0],
        caption="Table 9. KPI-4 fault-recovery campaign breakdown by category (N = 250, Seed 505 simulation).",
        font_pt=8.8,
    )
    add_figure(doc, ASSETS_DIR / "fig_kpi4_faults.png", "Figure 14. KPI-4 fault-recovery rates across 10 designed and unexpected categories (N = 250, Seed 505 simulation).", width_mm=140.0, max_height_mm=92.0)

    add_section_heading(doc, "7.5", "Load and latency")
    add_body(
        doc,
        f"Executing python acceptance/kpi/http_load_test.py live on this workstation yielded fresh loopback measurements (Figure 15). Under 35 sequential trials after 10 warm-up requests using time.monotonic(), O2-raw recorded p50 = {k6_live['o2_raw_baseline']['latency_p50_ms']:.1f} ms, p95 = {k6_live['o2_raw_baseline']['latency_p95_ms']:.1f} ms and p99 = {k6_live['o2_raw_baseline']['latency_p99_ms']:.1f} ms, setting the 0.80x ceiling at {k6_live['specification_target_comparison']['ceiling_target_ms']:.1f} ms. Both O2-cached and the Final System (/entities) recorded p50 = 0.0 ms and p95 = p99 = {k6_live['final_system']['latency_p95_ms']:.1f} ms with 0 failures—a 74.2% reduction below O2-raw p95. The quantized 0.0 / 16.0 ms readings occur because Windows time.monotonic() advances in 15.625 ms timer ticks (sub-tick responses report 0.0 ms, single-tick boundaries report 16.0 ms); the earlier committed snapshot on another run reported 17.80 ms Final p95 versus 82.25 ms O2-raw p95."
    )
    add_body(
        doc,
        f"Under strict open-loop HTTP load (50 req/s for 60 s = 3,000 scheduled requests), the Final System completed all 3,000 requests with 0 failures (0.00% error rate; p50 = {k5_live['final_system']['latency_p50_ms']:.1f} ms, p95 = {k5_live['final_system']['latency_p95_ms']:.1f} ms, p99 = {k5_live['final_system']['latency_p99_ms']:.1f} ms). By contrast, O2-raw saturated its socket backlog, completing 326 and failing 2,674 requests (89.13% error rate; vs 78.60% / 2,358 failed in the earlier committed snapshot). A secondary bug in http_load_test.py writes a hardcoded 'tie' string into status_note even when tie_observed is false."
    )
    add_figure(doc, ASSETS_DIR / "fig_kpi5_6_load_latency.png", "Figure 15. KPI-6 loopback socket latency (35 trials) and KPI-5 50 req/s open-loop error rate (live loopback).", width_mm=142.0, max_height_mm=80.0)

    add_section_heading(doc, "7.6", "Provisional rubric scores and rater status")
    add_body(
        doc,
        f"Automated Frozen Rubric v1.2 scoring produced {k1['kpi1_mean_score']:.2f}/100 on KPI-1 (vs {k1['o2_baseline']:.2f} O2, +{k1['lift_points']:.2f}) and {k3['kpi3_mean_score']:.2f}/100 on KPI-3 (vs {k3['o2_baseline']:.2f} O2, +{k3['lift_points']:.2f}, eliminating the 100.0 ceiling effect). However, running acceptance/raters/kappa_calculator.py on both KPI-1 and KPI-3 CSV templates returned AWAITING_HUMAN_RATINGS with kappa=None. Consequently, KPI-1 and KPI-3 remain provisional pre-scores rather than validated human ratings. Additionally, rubric_scorer.py contains a stale discrimination_note string citing 94.62/57.50 (+37.12) and kpi1_stale_rubric.json hardcodes n=45/n=15 group labels whereas Seed 999 has 42 active and 18 ghost services."
    )

    add_section_heading(doc, "7.7", "Ablation and sensitivity")
    add_body(
        doc,
        "Re-running acceptance/kpi/o3_ablation_sensitivity.py on dev Seed 101 simulation data (1,560 weekly observations) revealed a material discrepancy between the script\u2019s hardcoded narrative strings (claiming 89.81% accuracy and 0.00% FPR) and the computed numbers recorded in ablation.json and sensitivity.json (Table 10, Figure 16). Computed 3-snapshot weekly hysteresis yielded 83.72% accuracy (13.08% FPR, 3.21% FNR), whereas dropping weekly-window smoothing yielded 87.12% (10.38% FPR, 2.50% FNR), because snapshots in weekly_ground_truth_180d.json are 7 days apart—meaning a 3-snapshot window spans 21 days rather than 3 days. Varying QPS thresholds from 0.00 to 1.00 produced identical 83.72% results on the binary pod-drain telemetry."
    )
    abl_rows = [
        [name.split(" (")[0], f"{vals['accuracy_percent']:.2f}%", f"{vals['false_positive_rate_percent']:.2f}%", f"{vals['false_negative_rate_percent']:.2f}%"]
        for name, vals in abl["experiments"].items()
    ]
    add_styled_table(
        doc,
        headers=["Ablation Configuration (Seed 101, n=1,560)", "Accuracy", "FPR", "FNR"],
        rows=abl_rows,
        col_widths_mm=[76.0, 24.0, 24.0, 24.0],
        caption="Table 10. O3 signal ablation and hysteresis sensitivity on dev Seed 101 simulation (n = 1,560).",
        font_pt=8.8,
    )
    add_figure(doc, ASSETS_DIR / "fig_o3_ablation.png", "Figure 16. O3 signal ablation and hysteresis window sensitivity on the dev partition (Seed 101 simulation).", width_mm=142.0, max_height_mm=80.0)

    add_section_heading(doc, "7.8", "Test and build results")
    add_styled_table(
        doc,
        headers=["Verification Suite / Tool", "Total", "Passed", "Failed / Error", "Observed Outcome (2026-11-25)"],
        rows=[
            ["Primary Pytest (Leakage, Unit, Acc, Neg)", "20", "20", "0", "PASS in 33.42 s (1 Starlette warning)"],
            ["Legacy Pytest (4 runnable files)", "38", "38", "0", "PASS in 42.07 s (4 sklearn n_splits=5 warnings)"],
            ["Legacy tests/test_o2_derivation.py", "1 file", "0", "1 collection err", "ModuleNotFoundError: No module named 'src.simulator'"],
            ["Frontend Vitest (npm test)", "2", "2", "0", "PASS in 82 ms (total 9.02 s)"],
            ["Frontend Build (npm run build)", "1 build", "0", "8 TS6133 errors", "FAIL in App.tsx & EntityModal.tsx"],
            ["Playwright E2E (run_e2e_screenshots.py)", "1 spec", "0", "1 blocked", "Missing bundled chromium_headless_shell-1255"],
            ["Ruff Static Linter", "5 dirs", "\u2014", "118 (32 backend)", "F401 unused imports, I001 sort, UP017, BLE001"],
            ["Mypy (--explicit-package-bases backend/)", "10 files", "9", "1 file (13 err)", "13 SQLAlchemy Column assignment errors in router.py"],
            ["Live 3-Server HTTP Smoke Checks", "15", "15", "0", "All /health, /ready, /metrics, /entities, /o2*, MockDir ok"],
        ],
        col_widths_mm=[50.0, 16.0, 16.0, 24.0, 42.0],
        caption="Table 11. Master test, build, static analysis and smoke verification summary.",
        font_pt=8.5,
    )

    add_section_heading(doc, "7.9", "Discussion and interpretation")
    add_body(
        doc,
        "The fresh experiments confirm two architectural strengths and two boundary truths. First, SQLite materialisation paired with multi-signal pod/QPS triangulation eliminates the 74.2\u201378.4% latency penalty and socket collapse of on-demand manifest parsing while lifting 180-day accuracy by +6.41 pp on virgin Seed 999. Second, the O4 circuit breaker maintains 100% read availability during directory blackouts. Conversely, the unexpected-fault campaign (0% recovery on CORRUPTED_DB, 45.95% on DISK_FULL), the 8 TS6133 TypeScript build errors and the script-versus-JSON discrepancy in o3_ablation_sensitivity.py show why raw outputs must be audited rather than relying on summary prose."
    )

    # ==================== CHAPTER 8 ====================
    add_chapter_title(doc, 8, "OUTCOMES, IMPACT, SUSTAINABILITY AND FEASIBILITY")

    add_section_heading(doc, "8.1", "Planned versus achieved technical outcome")
    add_body(
        doc,
        "O1 produced frozen charter, requirements, ADRs and rubrics (pending human stakeholder signatures). O2 delivered regex-based manifest/Git derivation with SQLite quarantine. O3 delivered stateless multi-signal ghost detection. O4 delivered circuit-broken directory verification, successor ranking and a React 18 TypeScript portal (with secondary routes and production tsc build cleanup remaining open). O5 delivered leak-free evaluation on Seed 999 across all six KPIs (with KPI-1/KPI-3 provisional pending human raters)."
    )

    add_section_heading(doc, "8.2", "Stakeholder outcome")
    add_body(
        doc,
        "Technical workflows for responders, platform operators and administrators are demonstrable locally via the live portal and Swagger UI. No developer user study, enterprise pilot or longitudinal operational deployment was conducted; therefore, stakeholder productivity gains remain unmeasured."
    )

    add_section_heading(doc, "8.3", "Intended impact versus demonstrated impact")
    add_body(
        doc,
        "The intended impact is reducing incident triage delays and manual catalogue maintenance across microservice teams. The demonstrated impact is restricted to controlled local experiments showing higher accuracy (+6.41 pp), higher fault recovery (+45.20 pp) and zero load errors at 50 req/s compared with an un-materialised O2 baseline."
    )

    add_section_heading(doc, "8.4", "SDG relevance")
    add_body(
        doc,
        "Identifying decommissioned ghost services and maintaining resilient service governance align conceptually with SDG 9 (resilient infrastructure) and SDG 12 (reducing wasted compute resources). No environmental or SDG indicator was measured directly."
    )

    add_section_heading(doc, "8.5", "Ethics, privacy and inclusion")
    add_body(
        doc,
        "Using synthetic employee rosters (@example.org) avoids real PII exposure during development and benchmarking. Any enterprise deployment querying real HR/LDAP records must implement data minimisation, role-based access control, TLS transport and employee notice regarding Git commit-author attribution."
    )

    add_section_heading(doc, "8.6", "Feasibility and operational cost")
    add_body(
        doc,
        "Operating on Python/FastAPI, SQLite and React avoids proprietary licensing costs and runs comfortably inside a 1 vCPU, 512 MB RAM envelope. Scaling beyond ~500 services or multiple API workers requires migrating from single-writer SQLite to PostgreSQL, replacing full-file telemetry_180d.json reads with incremental streaming, and deduplicating quarantine records."
    )

    add_section_heading(doc, "8.7", "Sustainability")
    add_body(
        doc,
        "Because Continuum is pure software without dedicated hardware fabrication, its sustainability profile centres on compute efficiency and software maintainability. Materialised SQLite caching reduced per-request CPU/disk work dramatically (eliminating 89.13% socket timeouts at 50 req/s), while deterministic rule logic avoids GPU training cycles required by ML alternatives."
    )

    add_section_heading(doc, "8.8", "Translation pathway")
    add_body(
        doc,
        "Transitioning CLOUD-96 to an enterprise pilot requires: (1) resolving the 8 TS6133 build errors and installing Playwright binaries in CI; (2) implementing PATCH /entities/{id}/owner, /people, /teams, /config, text/plain /metrics and API-key/JWT RBAC middleware; (3) populating evidences and audit_events during /ingest; (4) completing two-rater human scoring for KPI-1/KPI-3; and (5) replacing simulated telemetry with read-only Kubernetes Informer and Prometheus scrapers."
    )

    # ==================== CHAPTER 9 ====================
    add_chapter_title(doc, 9, "PROJECT EXECUTION, REVIEW-GATE CLOSURE AND TEAM CONTRIBUTIONS")

    add_section_heading(doc, "9.1", "Semester and phase synthesis")
    add_body(
        doc,
        "Repository records (docs/contributions.md, docs/gap-audit.md and git commit history) document progression from an initial prototype (src/) through a formal gap audit that uncovered data leakage and missing O2/O3/UI components, followed by a complete re-architecture across backend/, frontend/, testbed/ and acceptance/ culminating in the Seed 999 evaluation and Continuum light-mode UI redesign (commits dbc6f96, fc5b36d, f8e3627, 1939105). Exact semester week dates and attendance logs are not stored in the repository."
    )

    add_section_heading(doc, "9.2", "Review gates and project closure")
    add_styled_table(
        doc,
        headers=["Gate", "Evaluation Focus", "Repository Evidence", "Date & Gate Sign-Off"],
        rows=[
            ["G0 \u2013 Project Initiation", "Problem validation, scope & objectives O1\u2013O5", "docs/charter.md, docs/problem-validation.md", "Date: __________\nApproval: __________"],
            ["R1 \u2013 Research Review", "Literature survey, Backstage comparison & gap audit", "docs/gap-audit.md, docs/source-to-claim-map.md", "Date: __________\nApproval: __________"],
            ["PDR \u2013 Preliminary Design", "Requirements, ADRs 001\u2013003, SLOs & data schema", "docs/requirements.md, docs/adr/, docs/slo.md", "Date: __________\nApproval: __________"],
            ["CDR \u2013 Critical Design", "Implemented O2/O3/O4 engines, React UI & testbed", "backend/, frontend/, testbed/", "Date: __________\nApproval: __________"],
            ["Final Defence", "Seed 999 simulation acceptance, live loopback & report", "acceptance/, report/evidence/, final report", "Date: __________\nApproval: __________"],
        ],
        col_widths_mm=[30.0, 44.0, 38.0, 36.0],
        caption="Table 12. Review-gate closure status and required sign-offs.",
        font_pt=8.8,
    )

    add_section_heading(doc, "9.3", "Risks, issues and changes")
    add_body(
        doc,
        "Six project risks were tracked in docs/risk-register.md: data leakage (RSK-01, mitigated by test_leakage_guard.py), directory outage (RSK-02, mitigated by O4 3-strike breaker), flapping heartbeats (RSK-03, mitigated by pod+QPS corroboration), malformed YAML crashes (RSK-04, mitigated by quarantine_records), p95 latency spikes (RSK-05, mitigated by SQLite materialisation) and unreproducible builds (RSK-06, mitigated by Dockerfile and lockfile). Key late-stage changes included upgrading the frozen acceptance partition from Seed 202 to virgin Seed 999 and hardening Rubric v1.2 to eliminate a KPI-3 100.0 ceiling effect."
    )

    add_section_heading(doc, "9.4", "Evidence and reproducibility management")
    add_body(
        doc,
        "Every claim in this report links via /report/CLAIMS.csv to raw JSON files, SHA-256 digests and sidecar command transcripts in /report/evidence/. Discrepancies observed between legacy docs and live outputs (such as run-log.json citing Seed 202 and o3_ablation_sensitivity.py citing 89.81%) are preserved transparently rather than hidden."
    )

    add_section_heading(doc, "9.5", "Team contributions")
    add_body(
        doc,
        f"Team {ctx['team_no']} executed the project through collaborative engineering with non-overlapping objective ownership across O1\u2013O5. Table 13 matches the front-matter responsibility allocation (Table A)."
    )
    contrib_rows_ch9 = [
        [mem["name"], mem["id"], mem["assigned_role"], mem["objective"], mem["key_contribution"]]
        for mem in ctx["members"]
    ]
    add_styled_table(
        doc,
        headers=["Member Name", "University ID", "Assigned Role", "Objective", "Key Engineering Contribution"],
        rows=contrib_rows_ch9,
        col_widths_mm=[28.0, 22.0, 26.0, 17.5, 54.5],
        caption="Table 13. Summary of team contributions and objective ownership.",
        font_pt=8.8,
    )

    add_section_heading(doc, "9.6", "Professional, ethical and AI-tool responsibilities")
    add_body(
        doc,
        "All team members remain accountable for source code correctness, experimental reproducibility and honest disclosure of provisional scores, simulation boundaries and unimplemented features. Supplementary AI assistance was restricted to language editing, syntax reference and boilerplate construction; Table 14 mirrors the front-matter register (Table B) pending final member confirmation."
    )
    ai_rows_ch9 = [
        [mem["name"], mem["ai_tool"], mem["ai_context"], mem["ai_section"], mem["ai_check"]]
        for mem in ctx["members"]
    ]
    add_styled_table(
        doc,
        headers=["Member Identifier", "AI Tool / Model", "Task Context", "Report Section", "Human Oversight & Verification"],
        rows=ai_rows_ch9,
        col_widths_mm=[25.0, 25.0, 28.0, 26.0, 44.0],
        caption="Table 14. Responsible AI-tool disclosure and verification register.",
        font_pt=8.5,
    )

    # ==================== CHAPTER 10 ====================
    add_chapter_title(doc, 10, "CONCLUSIONS, CONTRIBUTIONS, LIMITATIONS AND FUTURE WORK")

    add_section_heading(doc, "10.1", "Mandate-level conclusion")
    add_body(
        doc,
        f"Continuum (CLOUD-96) demonstrates that enterprise developer portal catalogues can detect decommissioned ghost services and departed owners autonomously without routine manual YAML upkeep. Across a frozen 180-day acceptance evaluation (Seed 999) and fresh socket load benchmarks, materialised multi-signal reconciliation outperformed the O2 baseline on accuracy ({k2['kpi2_accuracy_percent']:.2f}% vs {k2['o2_baseline_percent']:.2f}%), fault recovery ({k4['final_system_percent']:.2f}% vs {k4['o2_baseline_percent']:.2f}%), load reliability (0.00% vs {k5_live['o2_baseline']['error_rate']*100:.2f}% error rate at 50 req/s) and tail latency ({k6_live['final_system']['latency_p95_ms']:.1f} ms vs {k6_live['o2_raw_baseline']['latency_p95_ms']:.1f} ms p95)."
    )

    add_section_heading(doc, "10.2", "O1\u2013O5 conclusion")
    for line in [
        "O1 \u2013 Completed technically through problem validation, requirements, ADRs 001\u2013003, risk register and Rubric v1.2; formal stakeholder signature remains open.",
        "O2 \u2013 Completed via regex-based manifest/Git/catalog-info derivation and SQLite quarantine isolation.",
        "O3 \u2013 Completed via deterministic pod, ingress QPS and tier commit-age triangulation with flapping-probe immunity.",
        "O4 \u2013 Core integration completed (circuit-broken directory client, successor ranking, SQLite store, React portal); secondary FR-5 routes, audit population, UI reassignment persistence and TS build fixes remain open.",
        f"O5 \u2013 Completed on frozen Seed 999 and live socket load/latency tests; KPI-1 ({k1['kpi1_mean_score']:.2f}) and KPI-3 ({k3['kpi3_mean_score']:.2f}) remain provisional pending two human raters.",
    ]:
        add_body(doc, line, space_after=4.0)

    add_section_heading(doc, "10.3", "Contribution")
    add_body(
        doc,
        "The project delivers: (1) a Backstage-compatible self-healing backend combining regex derivation, quarantine isolation, multi-signal ghost detection and a 3-strike circuit breaker; (2) a decoupled React 18 TypeScript operator portal; (3) a deterministic multi-noise 180-day testbed generator and fault-capable mock directory; and (4) a zero-leakage dual-partition evaluation harness with cluster bootstrap, 250-event fault campaign and open-loop HTTP socket benchmarks."
    )

    add_section_heading(doc, "10.4", "Limitations")
    add_body(
        doc,
        "Principal limitations include synthetic single-host evaluation at 60-service scale, provisional status of KPI-1/KPI-3 without human kappa ratings, 8 TS6133 errors blocking npm run build, missing bundled Playwright Chromium binary, unimplemented /people, /teams and /config endpoints, unpopulated evidences and audit_events tables, alert()-stubbed owner reassignment in EntityModal.tsx, unauthenticated API endpoints, 13 Mypy SQLAlchemy typing errors, and unrecoverable SQLite file corruption (0.00% on CORRUPTED_DB)."
    )

    add_section_heading(doc, "10.5", "Recommendations")
    add_body(
        doc,
        "Priority next steps are: (1) remove the 8 unused imports/variables in App.tsx and EntityModal.tsx and install Playwright Chromium in CI; (2) add sys.path setup to kpi2_cluster_bootstrap.py and rubric_scorer.py and fix hardcoded prose in o3_ablation_sensitivity.py and http_load_test.py; (3) wire EntityModal \u201cFix Owner\u201d to a real PATCH endpoint and populate evidences/audit_events; (4) enforce API-key/JWT RBAC middleware and text/plain Prometheus output on /metrics; and (5) complete two-rater human evaluation for KPI-1 and KPI-3."
    )

    add_section_heading(doc, "10.6", "Final statement")
    add_body(
        doc,
        "Within its single-host synthetic testbed boundary, Continuum establishes a reproducible software engineering architecture for self-healing developer portal catalogues. Broader claims of production readiness, enterprise security compliance or real-world organisational adoption remain outside the demonstrated evidence."
    )

    # ==================== REFERENCES ====================
    add_front_title(doc, "REFERENCES", bookmark_name="_Toc_refs", use_heading_1=True)
    for ref in REFERENCES:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        add_rich_text(p, ref, size_pt=11.5)

    # ==================== APPENDIX A ====================
    add_front_title(doc, "APPENDIX A \u2013 IMPLEMENTED API ENDPOINTS, CONFIGURATION PARAMETERS AND DECISION STATES", bookmark_name="_Toc_appa", use_heading_1=True)
    add_body(doc, "Table 15 inventories every REST route verified on backend.app.main:app (10 application endpoints plus 4 FastAPI OpenAPI/docs routes) and testbed.mock_directory.service:app. Decision states are: staleness_state in {ACTIVE, STALE, ORPHANED, UNKNOWN}; owner_status in {VALID, DEPARTED, TRANSFERRED, GROUP_EMPTY, UNKNOWN}.")
    add_styled_table(
        doc,
        headers=["Method", "Endpoint", "Parameters", "Response & Status Codes", "Purpose"],
        rows=[
            ["GET", "/health", "None", "200 HealthStatus", "Operational mode, DB/directory status & counts"],
            ["GET", "/ready", "None", "200 {\"ready\": true}", "Liveness/readiness probe"],
            ["GET", "/metrics", "None", "200 JSON string (defect: not text/plain)", "Prometheus gauge metrics"],
            ["GET", "/entities", "state, team, tier, search, skip, limit", "200 list[EntityResponse]", "Filtered, paginated catalogue listing"],
            ["GET", "/entities/{entity_id}", "Path: entity_id", "200 EntityResponse | 404", "Fetch single entity details"],
            ["GET", "/entities/{entity_id}/evidence", "Path: entity_id", "200 list[EvidenceItem]", "Fetch child evidence rows"],
            ["GET", "/o2/entities", "None", "200 list[dict] (conf=0.50)", "Un-materialised O2 baseline (parses disk per req)"],
            ["GET", "/o2-cached/entities", "None", "200 list[dict] (60 s cache)", "In-memory cached O2 baseline"],
            ["POST", "/ingest", "Query: day_index=179", "200 IngestStatusResponse", "Run O2+O3+O4 pipeline & upsert SQLite"],
            ["POST", "/admin/inject-fault", "Query: fault_type", "200 JSON | 400", "Toggle probes_down, directory_circuit_break, recover"],
            ["GET", "MockDir /users/{email}", "Path: email (:8001)", "200 DirectoryUser | 404 | 5xx", "Mock HR/LDAP user lookup"],
            ["POST", "MockDir /admin/faults & /reset", "Body: FaultConfig", "200 JSON", "Inject/clear latency, 5xx or blackout"],
        ],
        col_widths_mm=[14.0, 34.0, 28.0, 34.0, 38.0],
        caption="Table 15. Implemented REST API endpoints across backend core and mock directory.",
        font_pt=8.0,
    )
    add_styled_table(
        doc,
        headers=["Setting Key (CLOUD96_*)", "Default Value", "Purpose"],
        rows=[
            ["database_url", "sqlite:///./cloud96.db", "SQLAlchemy database connection string"],
            ["manifests_dir / gitlogs_dir / catalog_info_dir", "fixtures/dev/raw_*", "O2 derivation source directories"],
            ["telemetry_file", "fixtures/dev/telemetry_180d.json", "180-day runtime telemetry feed"],
            ["directory_service_url", "http://localhost:8001", "External HR/LDAP directory base URL"],
            ["directory_timeout_seconds", "2.0", "HTTPX per-request timeout"],
            ["directory_cache_ttl_seconds", "300", "In-memory directory lookup TTL (s)"],
            ["circuit_breaker_failure_threshold", "3", "Consecutive failures before opening circuit"],
            ["api_key_secret / admin_api_key", "<REDACTED>", "Configured secrets (not yet enforced in router.py)"],
        ],
        col_widths_mm=[48.0, 44.0, 56.0],
        caption="Table 16. Application configuration parameters (CLOUD96_* prefix, secrets redacted).",
        font_pt=8.0,
    )

    # ==================== APPENDIX B ====================
    add_front_title(doc, "APPENDIX B \u2013 SCRIPT, TEST AND CONFIGURATION INVENTORY", bookmark_name="_Toc_appb", use_heading_1=True)
    add_body(doc, "Table 17 lists the verified scripts, test suites, build manifests and evidence artefacts in the repository (all credentials redacted; paths normalised).")
    add_styled_table(
        doc,
        headers=["Category", "Repository Path", "Purpose & Execution Notes"],
        rows=[
            ["Backend Core", "backend/app/main.py, api/v1/router.py, models/domain.py", "FastAPI app, 10 endpoints + docs, 5 SQLAlchemy tables"],
            ["Engines", "backend/app/{derivation,staleness,ownership}/*.py", "O2 Deriver, O3 StaleServiceDetector, O4 DirectoryClient/OwnershipChecker"],
            ["Frontend", "frontend/src/App.tsx, components/*.tsx", "React 18 SPA; Vitest passes 2/2; tsc fails 8 TS6133 errors"],
            ["Testbed", "testbed/generator/hardened_generator.py, mock_directory/service.py", "Seeded 180d generator & fault-injectable mock directory"],
            ["Primary Tests", "tests/test_leakage_guard.py, backend/tests/unit/, acceptance/runners/, acceptance/negative_tests/", "20/20 PASS in 33.42 s"],
            ["Legacy Tests", "tests/test_{o2_baseline,o3_design,integration}.py, tests/acceptance/", "38/38 PASS; tests/test_o2_derivation.py fails collection (no src.simulator)"],
            ["KPI Runners", "acceptance/kpi/{kpi2_cluster_bootstrap,fault_campaign,http_load_test,o3_ablation_sensitivity,rubric_scorer}.py", "kpi2 & rubric_scorer require PYTHONPATH=. from root"],
            ["Build & CI", "Makefile, docker/Dockerfile, requirements.{txt,lock}, .github/workflows/", "Dockerfile pinned python:3.11.9-slim; .github/workflows empty"],
            ["Evidence Logs", "report/evidence/E-SHOT-001..018.{png,txt}, raw_results/*", "Fresh terminal captures, live Chrome screenshots & raw JSON/CSV outputs"],
        ],
        col_widths_mm=[24.0, 62.0, 62.0],
        caption="Table 17. Repository script, test, and evidence inventory.",
        font_pt=8.3,
    )

    # ==================== APPENDIX C ====================
    add_front_title(doc, "APPENDIX C \u2013 EVALUATION REPRODUCIBILITY RECORD", bookmark_name="_Toc_appc", use_heading_1=True)
    repro_lines = [
        ("Evaluation Date", "2026-11-25 (UTC timestamps recorded per sidecar file in report/evidence/E-SHOT-*.txt)."),
        ("Operating System", "Microsoft Windows 11 Home Single Language (10.0.26200, AMD64)."),
        ("CPU & Memory", "12th Gen Intel(R) Core(TM) i5-1240P (12 cores, 16 logical processors); 15.68 GB physical RAM; benchmark target envelope 1 vCPU, 512 MB budget."),
        ("Toolchain Versions", "Python 3.12.10; Node.js v22.12.0; npm 11.5.2; FastAPI 0.165.0; Uvicorn 0.54.0; SQLAlchemy 2.1.9; Pydantic 2.14.4; HTTPX 0.28.1; Pytest 9.2.0; Vitest 1.6.1; Ruff 0.17.6; Mypy 2.4.1."),
        ("Git Repository State", "Branch master, commit 1939105; local release tag NOT created (pending user confirmation)."),
        ("Dataset Seeds & Hashes", "Dev partition Seed 101 (oracle SHA-256 A266175D0269F5AA8A2E9849E9C13F25B384FDDB07621FF348D3DA0F17023F45); Frozen Acceptance Seed 999 (oracle SHA-256 721A9C00E47B9860B9E277F55CF6A10434E94606688A9C6922F6D74DADFDDBBA; weekly SHA-256 06BF92FD8F369DC6A285C245AADD4CA5BB8D0D86ADFB96D543ED0FF14D3DAD1E); Multi-seed spread 202\u2013206; Fault campaign Seed 505."),
        ("Executed Commands", "pytest primary (20/20); pytest legacy (38/38 + 1 error); npm test (2/2) & npm run build (8 TS6133 fail); ruff & mypy; acceptance/kpi/run_e2e_screenshots.py (blocked); PYTHONPATH=. kpi2_cluster_bootstrap.py, fault_campaign.py, rubric_scorer.py, o3_ablation_sensitivity.py, http_load_test.py, kappa_calculator.py."),
        ("Evidence Artifacts", "report/evidence/E-SHOT-001..018 (.png + .txt), report/evidence/raw_results/*.json, *.csv, SHA256SUMS.txt, report/CLAIMS.csv, report/OPEN_ITEMS.md, report/QA_LOG.md."),
    ]
    for lbl, val in repro_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        r_lbl = p.add_run(f"{lbl}: ")
        r_lbl.font.name = "Times New Roman"
        r_lbl.font.size = Pt(12)
        r_lbl.font.bold = True
        r_lbl.font.color.rgb = BLACK
        add_rich_text(p, val, size_pt=12)


def export_pdf_word_com(docx_path: Path, pdf_path: Path, update_fields: bool = True) -> None:
    """Update Word SEQ/PAGEREF fields, repaginate, save DOCX and export PDF via Word COM."""
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open('{str(docx_path)}')
    if ('{str(update_fields)}' -eq 'True') {{
        $doc.Fields.Update() | Out-Null
    }}
    $doc.Repaginate()
    $doc.Save()
    $doc.SaveAs([ref]'{str(pdf_path)}', [ref]17)
    $doc.Close($false)
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)
    # Strip PDF author/producer metadata cleanly with PyMuPDF
    pdf_doc = fitz.open(str(pdf_path))
    pdf_doc.set_metadata({"title": "", "author": "", "subject": "", "keywords": "", "creator": "", "producer": ""})
    tmp_pdf = pdf_path.with_suffix(".tmp.pdf")
    pdf_doc.save(str(tmp_pdf), garbage=4, deflate=True)
    pdf_doc.close()
    tmp_pdf.replace(pdf_path)


def extract_page_map(pdf_path: Path, toc_items, figures_list, tables_list) -> dict[str, str]:
    """Scan the rendered PDF to find the exact 1-based page number of every TOC/LOF/LOT item."""
    pdf = fitz.open(str(pdf_path))
    pages_text = [page.get_text("text") for page in pdf]
    pdf.close()

    def norm(s: str) -> str:
        return re.sub(r"\s+", " ", s).strip().lower()

    def is_toc_or_list_page(idx: int) -> bool:
        t = pages_text[idx]
        return len(re.findall(r"\.{4,}", t)) >= 3

    # Find the real List of Abbreviations page (NOT a dotted-leader TOC page)
    abbr_idx = None
    for idx in range(5, len(pages_text)):
        if not is_toc_or_list_page(idx) and "list of abbreviations and acronyms" in norm(pages_text[idx]):
            abbr_idx = idx
            break
    if abbr_idx is None:
        abbr_idx = 15

    pmap: dict[str, str] = {}
    body_start = abbr_idx + 1
    ch10_idx = body_start

    for label, key, _, is_ch in toc_items:
        if key == "refs":
            for idx in range(ch10_idx, len(pages_text)):
                if re.search(r"^\s*REFERENCES\s*$", pages_text[idx], re.M):
                    pmap[key] = str(idx + 1)
                    break
            continue
        if is_ch:
            m_ch = re.match(r"^(CHAPTER \d+)\s+", label)
            ch_token = m_ch.group(1) if m_ch else label
            for idx in range(body_start, len(pages_text)):
                if re.search(rf"^\s*{re.escape(ch_token)}\s*$", pages_text[idx], re.M):
                    pmap[key] = str(idx + 1)
                    if key == "ch10":
                        ch10_idx = idx
                    break
            continue
        if key.startswith("app"):
            app_tok = label.split()[0] + " " + label.split()[1]  # e.g. APPENDIX A
            for idx in range(ch10_idx, len(pages_text)):
                if re.search(rf"^\s*{re.escape(app_tok)}\b", pages_text[idx], re.M):
                    pmap[key] = str(idx + 1)
                    break
            continue

        needle = norm(label)
        for idx in range(body_start, len(pages_text)):
            if needle in norm(pages_text[idx]):
                pmap[key] = str(idx + 1)
                break

    for cap, fkey in figures_list:
        fig_prefix = norm(cap.split(".")[0] + ".")
        for idx in range(body_start, len(pages_text)):
            if re.search(rf"\b{re.escape(fig_prefix)}", norm(pages_text[idx])):
                pmap[fkey] = str(idx + 1)
                break

    for cap, tkey in tables_list:
        tbl_prefix = norm(cap.split(".")[0] + ".")
        for idx in range(body_start, len(pages_text)):
            if re.search(rf"\b{re.escape(tbl_prefix)}", norm(pages_text[idx])):
                pmap[tkey] = str(idx + 1)
                break

    return pmap


def build_single_variant(variant: str) -> None:
    ctx = get_team_context(variant)
    metrics = load_raw_metrics()
    stem = "CLOUD-96_Final_Report_C2C-163" if variant == "TEAM" else f"CLOUD-96_Final_Report_{variant}"
    out_docx = REPORT_DIR / f"{stem}.docx"
    out_pdf = REPORT_DIR / f"{stem}.pdf"

    page_map: dict[str, str] = {}
    for pass_num in range(1, 3):
        doc = Document()
        setup_page_and_styles(doc)
        build_cover_and_inner_title(doc, ctx)
        toc_items, figures_list, tables_list = build_front_matter(doc, ctx, metrics, page_map)
        build_chapters_and_appendices(doc, ctx, metrics)
        scrub_doc_metadata(doc)
        doc.save(str(out_docx))

        export_pdf_word_com(out_docx, out_pdf, update_fields=True)
        new_map = extract_page_map(out_pdf, toc_items, figures_list, tables_list)
        if pass_num > 1 and new_map == page_map:
            print(f"[{variant}] Converged cleanly at pass {pass_num}!")
            break
        page_map = new_map
        print(f"[{variant}] Pass {pass_num} mapped {len(page_map)} entries.")

    pdf = fitz.open(str(out_pdf))
    print(f"[{variant}] Final PDF pages: {len(pdf)} -> {out_pdf}")
    pdf.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=["TEAM", "INDIVIDUAL", "BOTH"], default="TEAM")
    args = parser.parse_args()
    variants = ["TEAM", "INDIVIDUAL"] if args.variant == "BOTH" else [args.variant]
    for v in variants:
        build_single_variant(v)


if __name__ == "__main__":
    main()
