"""
Test partition integrity and anti-leakage guards.
Ensures that no code under backend/ or src/ imports or references the frozen acceptance partition directly.
The acceptance partition must only ever be accessed by external evaluation runners in acceptance/.
"""
from pathlib import Path
import re
import pytest

ROOT_DIR = Path(__file__).parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
SRC_DIR = ROOT_DIR / "src"


def test_no_acceptance_partition_leakage_in_backend_or_src():
    """Fail if any python source file under backend/ or src/ references 'fixtures/acceptance' or 'acceptance'."""
    forbidden_pattern = re.compile(r'fixtures[/\\]acceptance|["\']acceptance["\']|ground_truth_oracle', re.IGNORECASE)
    violations = []

    for check_dir in [BACKEND_DIR, SRC_DIR]:
        if not check_dir.exists():
            continue
        for py_file in check_dir.rglob("*.py"):
            content = py_file.read_text(encoding="utf-8")
            matches = forbidden_pattern.findall(content)
            if matches:
                violations.append(f"{py_file.relative_to(ROOT_DIR)}: found forbidden references {matches}")

    assert not violations, f"Data leakage detected! Code must not reference acceptance partition: {violations}"


def test_acceptance_oracle_hash_integrity():
    """Verify that the frozen acceptance partition has not been tampered with."""
    import hashlib
    oracle_path = ROOT_DIR / "fixtures" / "acceptance" / "ground_truth_oracle.json"
    assert oracle_path.exists(), "Acceptance oracle missing!"

    hasher = hashlib.sha256()
    with open(oracle_path, "rb") as f:
        hasher.update(f.read())
    digest = hasher.hexdigest().upper()

    expected_hash = "721A9C00E47B9860B9E277F55CF6A10434E94606688A9C6922F6D74DADFDDBBA"
    assert digest == expected_hash, f"Acceptance oracle hash mismatch! Expected {expected_hash}, got {digest}"


def test_determinism_same_seed_same_hash():
    """Verify determinism: generating with the same seed must produce bit-for-bit identical hashes."""
    import tempfile
    import hashlib
    from testbed.generator.hardened_generator import generate_hardened_dataset

    with tempfile.TemporaryDirectory() as tmpdir:
        generate_hardened_dataset(seed=999, out_dir=tmpdir)
        p1 = Path(tmpdir) / "ground_truth_oracle.json"
        h1 = hashlib.sha256(p1.read_bytes()).hexdigest()

    with tempfile.TemporaryDirectory() as tmpdir2:
        generate_hardened_dataset(seed=999, out_dir=tmpdir2)
        p2 = Path(tmpdir2) / "ground_truth_oracle.json"
        h2 = hashlib.sha256(p2.read_bytes()).hexdigest()

    assert h1 == h2, f"Generator is non-deterministic! {h1} != {h2}"
