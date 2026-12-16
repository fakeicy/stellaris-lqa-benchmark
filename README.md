# stellaris-lqa-benchmark

**简体中文** | [English](README.en.md)

面向《群星》（*Stellaris*）Mod 的 **英译简体中文（`en -> zh-CN`）LQA 实战回归评测基准、真实成本账单与错例复盘仓库**，与通用 LQA 工具 [LocGuard](https://github.com/fakeicy/locguard) 配套使用。

> **范围与版权声明**  
> 本仓库**不是**模型微调训练集，也**不分发** Paradox Interactive 游戏本体官中文件或第三方 Mod 的完整原文。仓库内仅包含：
> 1. **5 个真实上线 Steam 工坊简中汉化 Mod**（共 4,447 行 / 62,851 英文词）的量化工程战绩与真实 API 账单；
> 2. 脱敏后的最小 LQA 错例回归测试集（复现真实线上抓出的 8 类典型本地化缺陷）；
> 3. 供《群星》正版玩家在本地提取官方英汉术语表的开源脚本（`scripts/extract_glossary.py`）。

---

## 一、5 个真实上线 Mod 工程账单与 LQA 战绩

| # | 原版 Mod（工坊 ID） | 体量（行 / 英文词） | 真实 LQA 与工程产出 |
| :-: | :--- | :---: | :--- |
| **0** | `Superstates (4.6 Update)` (`3852995114`) | 997 / 17,591 | 已上线工坊（`3856584589`）；100 条高危消融对比：标记完整率 **51% → 100%**，术语违背 **43 → 0**；游戏实测 `error.log` 0 本地化报错 |
| **1** | `Space Elevators` (`2754434184`) | 175 / 631 | 2.2s 完成翻译；抓出 3 条句首 `\n`/`$VAR$` 吞噬 + 4 条虫族术语串味（`transports→运输虫`、`assembly lines→组装丝缕`） |
| **2** | `Overpowered Civics Mod Updated` (`3116804238`) | 200 / 1,967 | 译前对齐 11 项核心术语；确定性 LQA 抓出 4 条双胞胎译名，语义二审修复 24 条 |
| **3** | `Expanded Mods Base` (`2994821528`) | 1,021 / 9,188 | 验证 `replace/` 覆盖目录映射；穿透 `scripted_triggers` 源码修正 6 条集合触发器；语义二审修复 80 条 |
| **4** | `Expanded Espionage and Diplomacy` (`2574175110`) | 2,054 / 33,474 | 双维度切批 + JSONL 断点缓存（42.3s）；语义二审修复 215 条；游戏 `error.log` 实测抓出 `\n\[` 非法转义并沉淀为 LocGuard `BAD_ESCAPE` 规则 |
| **合计** | **5 个 Mod** | **4,447 / 62,851** | **总 API 成本：¥3.15**（#0 为 ¥0.11；#1~#4 全量翻译 + 全量 LLM 二审共 580 次请求 / 851,184 Tokens / ¥3.04）；**游戏内挂载 0 本地化报错** |

结构化数据见 [`metrics/five_mods_summary.json`](metrics/five_mods_summary.json)。

---

## 二、一键复现 LQA 回归测试集

先安装 `locguard`（例如 `pip install -e ../locguard`），然后运行：

```bash
python scripts/run_benchmark.py
```

脚本会自动串联执行：
1. `locguard audit`：使用群星英译简中自定义标准 [`cases/stellaris_custom_standard.json`](cases/stellaris_custom_standard.json)（基于 **MQM Core** 官方标准扩展）与最小评测术语表 [`cases/sample_glossary.json`](cases/sample_glossary.json) 质检 `cases/real_bug_regressions/`；
2. `locguard trace`：扫描 `cases/real_bug_regressions/common/scripted_triggers/`，为词条附加源码 `±10` 行上下文；
3. `locguard report --lang zh`：生成单文件中文交互式审校报告 `out/benchmark_report.html`；
4. 自动断言验证 **8 类真实缺陷全部命中**（`PLACEHOLDER_MISMATCH`、`BAD_ESCAPE`、`FULLWIDTH_ICON_DELIMITER`、`COLOR_TAG_UNCLOSED`、`GLOSSARY_VIOLATION`、`CUSTOM_FORBIDDEN_TERM`、`TWIN_TRANSLATION`、`SOURCE_LEFTOVER`），干净对照词条 `bench_clean_ok` **0 误报**，且 `has_elitist_civic_tooltip` 精确穿透到 `scripted_triggers` 源码。

---

## 三、本地提取《群星》完整官中英汉术语表（正版玩家）

出于版权合规，本仓库不直接附带 34,000+ 条游戏本体官中词库。如果你本地安装了正版《群星》，可运行以下脚本一键生成完整英汉术语表：

```bash
python scripts/extract_glossary.py \
  --game-dir "C:/Program Files (x86)/Steam/steamapps/common/Stellaris" \
  --out-dir data
```

生成 `data/stellaris_core_glossary.json` 后，即可直接通过 `locguard audit --glossary data/stellaris_core_glossary.json` 接入质检。
