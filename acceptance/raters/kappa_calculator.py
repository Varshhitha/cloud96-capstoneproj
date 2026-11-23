"""
Official Cohen's Kappa Calculator for Human Raters (KPI-1 & KPI-3).
Usage:
  python acceptance/raters/kappa_calculator.py --rater1 acceptance/raters/kpi1_rater1_template.csv --rater2 acceptance/raters/kpi1_rater2_template.csv
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def calculate_human_kappa(csv1: str, csv2: str) -> dict:
    categories = [0.0, 50.0, 80.0, 100.0]
    
    ratings1 = []
    ratings2 = []

    with open(csv1, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("score"):
                ratings1.append(float(row["score"]))

    with open(csv2, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("score"):
                ratings2.append(float(row["score"]))

    if not ratings1 or not ratings2:
        return {
            "status": "AWAITING_HUMAN_RATINGS",
            "message": "One or both rater CSV files are blank. Human ratings are required before kappa can be calculated.",
            "kappa": None,
        }

    if len(ratings1) != len(ratings2):
        raise ValueError(f"Rater files have mismatched sample counts: {len(ratings1)} vs {len(ratings2)}")

    n = len(ratings1)
    matrix = {c1: {c2: 0 for c2 in categories} for c1 in categories}

    for r1, r2 in zip(ratings1, ratings2):
        c1 = min(categories, key=lambda c: abs(c - r1))
        c2 = min(categories, key=lambda c: abs(c - r2))
        matrix[c1][c2] += 1

    po = sum(matrix[c][c] for c in categories) / n
    pe = sum(
        (sum(matrix[c][c_other] for c_other in categories) / n) *
        (sum(matrix[c_other][c] for c_other in categories) / n)
        for c in categories
    )
    kappa = (po - pe) / (1.0 - pe) if pe < 1.0 else 1.0

    return {
        "status": "COMPUTED",
        "sample_count": n,
        "observed_agreement_po": round(po, 4),
        "chance_agreement_pe": round(pe, 4),
        "cohens_kappa": round(kappa, 4),
        "agreement_level": "Almost Perfect" if kappa >= 0.85 else ("Substantial" if kappa >= 0.70 else "Poor"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Human Rater Cohen's Kappa Calculator")
    parser.add_argument("--rater1", required=True)
    parser.add_argument("--rater2", required=True)
    args = parser.parse_args()

    result = calculate_human_kappa(args.rater1, args.rater2)
    print(result)
