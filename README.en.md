# stellaris-lqa-benchmark

[简体中文](README.md) | **English**

Real-world **English → Simplified Chinese (`en -> zh-CN`)** LQA regression benchmark, cost ledger, and case study repository for *Stellaris* mods — designed to pair with [LocGuard](https://github.com/fakeicy/locguard).

> **Scope & Copyright Notice**  
> This repository is **not** a model fine-tuning dataset and does **not** redistribute proprietary Paradox Interactive localisation files or full third-party mod text. It contains:
> 1. Quantitative engineering metrics & API cost records from **5 shipped Steam Workshop CN localisation mods** (4,447 lines / 62,851 English words);
> 2. Minimal, sanitized regression fixtures reproducing real LQA failure modes;
> 3. A local glossary extraction script (`scripts/extract_glossary.py`) for licensed *Stellaris* owners.

---

## 1. Five Shipped Mods — Production Ledger

| # | Source Mod (Workshop ID) | Volume (Lines / EN Words) | Real LQA & Engineering Outcomes |
| :-: | :--- | :---: | :--- |
| **0** | `Superstates (4.6 Update)` (`3852995114`) | 997 / 17,591 | Shipped (`3856584589`); 100-entry high-risk ablation: **51% → 100%** markup integrity, **43 → 0** glossary violations; `error.log` 0 loc errors |
| **1** | `Space Elevators` (`2754434184`) | 175 / 631 | 2.2s translation; caught 3 swallowed `\n`/`$VAR$` + 4 hive-mind term bleeds (`transports→运输虫`, `assembly lines→组装丝缕`) |
| **2** | `Overpowered Civics Mod Updated` (`3116804238`) | 200 / 1,967 | Aligned 11 domain terms upfront; caught 4 twin translations + 24 semantic fixes |
| **3** | `Expanded Mods Base` (`2994821528`) | 1,021 / 9,188 | Validated `replace/` overrides; traced `scripted_triggers` source code to fix 6 group triggers; 80 semantic fixes |
| **4** | `Expanded Espionage and Diplomacy` (`2574175110`) | 2,054 / 33,474 | Dual-dimension batching + JSONL checkpoint cache (42.3s); 215 semantic fixes; in-game `error.log` caught `\n\[` illegal escape |
| **Total** | **5 Mods** | **4,447 / 62,851** | **Total API Cost: ¥3.15** (Mod #0: ¥0.11; Mods #1–#4 full translation + LLM LQA: 580 requests / 851,184 tokens / ¥3.04); **0 in-game loc errors** |

Machine-readable metrics: [`metrics/five_mods_summary.json`](metrics/five_mods_summary.json).

---

## 2. Quickstart: Reproduce the LQA Regression Suite

Install `locguard` in your environment (e.g. `pip install -e ../locguard`), then run:

```bash
python scripts/run_benchmark.py
```

This runs:
1. `locguard audit` on `cases/real_bug_regressions/` using `cases/stellaris_custom_standard.json` (extending **MQM Core**) + `cases/sample_glossary.json`;
2. `locguard trace` against `cases/real_bug_regressions/common/scripted_triggers/`;
3. `locguard report --lang zh` to generate `out/benchmark_report.html`;
4. Assertions verifying all **8 real defect classes** are caught (`PLACEHOLDER_MISMATCH`, `BAD_ESCAPE`, `FULLWIDTH_ICON_DELIMITER`, `COLOR_TAG_UNCLOSED`, `GLOSSARY_VIOLATION`, `CUSTOM_FORBIDDEN_TERM`, `TWIN_TRANSLATION`, `SOURCE_LEFTOVER`), `0` false positives on `bench_clean_ok`, and exact code-context resolution for `has_elitist_civic_tooltip`.

---

## 3. Extract Full Official EN → ZH Glossary Locally (Licensed Owners)

If you own *Stellaris* locally, generate the full official EN → Simplified Chinese glossary without relying on redistributed files:

```bash
python scripts/extract_glossary.py \
  --game-dir "C:/Program Files (x86)/Steam/steamapps/common/Stellaris" \
  --out-dir data
```

Then pass `--glossary data/stellaris_core_glossary.json` to `locguard audit` or `locguard review`.
