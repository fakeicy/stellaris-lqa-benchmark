"""Run the Stellaris EN->ZH LQA regression benchmark using LocGuard.

Usage:
    python scripts/run_benchmark.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_DIR = ROOT / "cases" / "real_bug_regressions"
OUT_DIR = ROOT / "out"

EXPECTED_RULES = {
    "PLACEHOLDER_MISMATCH",
    "BAD_ESCAPE",
    "FULLWIDTH_ICON_DELIMITER",
    "COLOR_TAG_UNCLOSED",
    "GLOSSARY_VIOLATION",
    "CUSTOM_FORBIDDEN_TERM",
    "TWIN_TRANSLATION",
    "SOURCE_LEFTOVER",
}


def run_cmd(cmd: list[str], allow_fail: bool = False) -> None:
    print("+", " ".join(cmd))
    res = subprocess.run(cmd, check=False)
    if not allow_fail and res.returncode != 0:
        raise SystemExit(f"Command failed with exit code {res.returncode}")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report_json = OUT_DIR / "benchmark_audit.json"
    report_html = OUT_DIR / "benchmark_report.html"

    # 1. Deterministic audit under Stellaris EN->ZH custom standard (extending MQM Core)
    run_cmd(
        [
            sys.executable,
            "-m",
            "locguard",
            "audit",
            "--source",
            str(CASES_DIR / "english"),
            "--target",
            str(CASES_DIR / "simp_chinese"),
            "--config",
            str(ROOT / "cases" / "stellaris_custom_standard.json"),
            "--glossary",
            str(ROOT / "cases" / "sample_glossary.json"),
            "--fail-on",
            "critical",
            "--output",
            str(report_json),
        ],
        allow_fail=True,  # Expected to fail CI gate because benchmark intentionally contains bugs
    )

    # 2. Trace code context (±10 lines) across all entries
    run_cmd(
        [
            sys.executable,
            "-m",
            "locguard",
            "trace",
            "--report",
            str(report_json),
            "--code-root",
            str(CASES_DIR),
            "--context-lines",
            "10",
            "--all-entries",
        ]
    )

    # 3. Generate interactive bilingual HTML report
    run_cmd(
        [
            sys.executable,
            "-m",
            "locguard",
            "report",
            "--report",
            str(report_json),
            "--lang",
            "zh",
            "--output",
            str(report_html),
        ]
    )

    # 4. Verify all expected defect classes were caught and clean entry has 0 findings
    data = json.loads(report_json.read_text(encoding="utf-8"))
    found_rules = set(data["summary"]["by_rule"].keys())
    missing = EXPECTED_RULES - found_rules
    clean_hits = [f for f in data["findings"] if f["key"] == "bench_clean_ok"]
    traced_trigger = data.get("code_traces", {}).get("has_elitist_civic_tooltip", {})

    if missing:
        raise SystemExit(f"Benchmark regression FAILED: missed expected rules {sorted(missing)}")
    if clean_hits:
        raise SystemExit(f"Benchmark regression FAILED: false positive on bench_clean_ok: {clean_hits}")
    if traced_trigger.get("status") != "resolved":
        raise SystemExit(f"Benchmark regression FAILED: expected has_elitist_civic_tooltip to resolve in code_traces")

    print(
        f"\nBenchmark PASSED: caught all {len(EXPECTED_RULES)} expected defect classes, "
        f"0 false positives on clean entry, code trace resolved scripted_triggers."
    )
    print(f"Interactive HTML report: {report_html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
