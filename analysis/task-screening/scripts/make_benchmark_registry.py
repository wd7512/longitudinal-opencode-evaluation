#!/usr/bin/env python3
"""Write the 50-benchmark candidate registry supplied for the panel review.

H = existing Harbor dataset or documented adapter.
A = agent-compatible, but needs integration work before it can run under HRR.

This file is a *registry*, not a panel. The panel is selected in select_panel.py.
"""

import csv
import os

ROWS = [
    (1, "General terminal and computer engineering", "Terminal-Bench 2.1", "General terminal operations", "H", "terminal-bench", ""),
    (2, "General terminal and computer engineering", "Terminal-Bench 4.1", "Advanced terminal operations", "H", "terminal-bench", ""),
    (3, "General terminal and computer engineering", "Long-Horizon Terminal-Bench", "Sustained multi-step execution", "A", "", "no documented adapter"),
    (4, "General terminal and computer engineering", "Terminal-Bench-Science", "Scientific computing", "H", "terminal-bench-science", "70 tasks at v0.1.0"),
    (5, "General terminal and computer engineering", "CompileBench", "Building and compiling software", "H", "compilebench", ""),
    (6, "General terminal and computer engineering", "ProgramBench", "Reconstructing complete programs", "H", "programbench", ""),
    (7, "General terminal and computer engineering", "SkillsBench", "Executing tasks using procedural skills", "H", "skillsbench", "Harbor-Mix only; no official adapter"),
    (8, "General terminal and computer engineering", "Android Bench", "Android software engineering", "H", "android-bench", ""),

    (9, "Repository-level software engineering", "SWE-bench Verified", "Real-world issue resolution", "H", "swebench", ""),
    (10, "Repository-level software engineering", "SWE-bench Pro", "Complex software engineering", "H", "swebenchpro", "license metadata conflict; verify"),
    (11, "Repository-level software engineering", "SWE-bench Multilingual", "Multilingual issue resolution", "H", "swebench_multilingual", ""),
    (12, "Repository-level software engineering", "Multi-SWE-bench", "Seven-language issue resolution", "H", "multi-swe-bench", ""),
    (13, "Repository-level software engineering", "SWE-PolyBench", "Bug fixes, features and refactoring", "A", "", "no documented adapter"),
    (14, "Repository-level software engineering", "SWE-rebench", "Recently created software issues", "H", "swe-rebench", ""),
    (15, "Repository-level software engineering", "DeepSWE", "Long-horizon software engineering", "H", "deep-swe", ""),
    (16, "Repository-level software engineering", "SWE-smith", "Generated repository-level issues", "H", "swesmith", ""),
    (17, "Repository-level software engineering", "SWE-Gym", "Repository-level issue resolution", "H", "swegym", ""),
    (18, "Repository-level software engineering", "SWE-Lancer Diamond IC", "Freelance software engineering", "H", "swelancer", ""),
    (19, "Repository-level software engineering", "FeatureBench", "Complex feature implementation", "H", "featurebench", ""),
    (20, "Repository-level software engineering", "SWE-EVO", "Long-horizon software evolution", "A", "", "no documented adapter"),
    (21, "Repository-level software engineering", "SWT-Bench", "Writing tests for real-world bugs", "H", "swtbench", ""),
    (22, "Repository-level software engineering", "SWE-Perf", "Software performance optimisation", "A", "", "no documented adapter"),
    (23, "Repository-level software engineering", "SWE-CI", "Continuous integration maintenance", "A", "", "no documented adapter"),
    (24, "Repository-level software engineering", "Commit0", "Implementing entire libraries", "A", "", "no documented adapter"),
    (25, "Repository-level software engineering", "DevEval", "Repository-level code development", "H", "deveval", ""),
    (26, "Repository-level software engineering", "TestGenEval", "Automated test suite generation", "A", "", "no documented adapter"),
    (27, "Repository-level software engineering", "RepoMod-Bench", "Repository modernisation", "A", "", "no documented adapter"),
    (28, "Repository-level software engineering", "ABC-Bench", "Automated software building", "H", "abc-bench", ""),
    (29, "Repository-level software engineering", "GSO", "Repository-level software optimisation", "H", "gso", "speedup metric is host-sensitive"),
    (30, "Repository-level software engineering", "SWE-Dev", "Feature-driven development", "A", "", "no documented adapter"),

    (31, "Scientific research and machine learning", "MLE-bench", "End-to-end ML development", "A", "", "no documented adapter"),
    (32, "Scientific research and machine learning", "RE-Bench", "Research engineering and experimentation", "A", "", "no documented adapter"),
    (33, "Scientific research and machine learning", "MLAgentBench", "Iterative ML experimentation", "A", "", "no documented adapter"),
    (34, "Scientific research and machine learning", "MLGym-Bench", "Autonomous ML research", "H", "mlgym-bench", ""),
    (35, "Scientific research and machine learning", "PaperBench", "Research paper implementation", "A", "", "no documented adapter"),
    (36, "Scientific research and machine learning", "CORE-Bench", "Computational reproducibility", "A", "", "no documented adapter"),
    (37, "Scientific research and machine learning", "ReplicationBench", "Scientific experiment replication", "H", "replicationbench", ""),
    (38, "Scientific research and machine learning", "ResearchCodeBench", "Implementing research contributions", "H", "research-code-bench", ""),
    (39, "Scientific research and machine learning", "EXP-Bench", "Designing and executing experiments", "A", "", "no documented adapter"),
    (40, "Scientific research and machine learning", "MLRC-Bench", "Developing novel ML methods", "A", "", "no documented adapter"),
    (41, "Scientific research and machine learning", "ScienceAgentBench", "Scientific data analysis", "A", "scienceagentbench", "38/102 deterministic; rest vision judge"),
    (42, "Scientific research and machine learning", "BixBench", "Bioinformatics workflows", "H", "bixbench", ""),

    (43, "Numerical computing and optimisation", "AlgoTune", "Numerical algorithm optimisation", "H", "algotune", "continuous speedup; host-sensitive"),
    (44, "Numerical computing and optimisation", "KernelBench", "GPU kernel implementation", "A", "", "GPU required"),
    (45, "Numerical computing and optimisation", "CodePDE", "Numerical PDE solutions", "H", "codepde", ""),

    (46, "Data science and data engineering", "DA-Code", "Agentic data science workflows", "H", "dacode", ""),
    (47, "Data science and data engineering", "ADE-Bench", "Analytics and data engineering", "H", "adebench", ""),
    (48, "Data science and data engineering", "Spider 2.0-DBT", "Database and SQL engineering", "H", "spider2-dbt", "Lite/Snow need warehouse credentials"),
    (49, "Data science and data engineering", "DE-Bench", "Airflow and dbt pipeline engineering", "A", "", "no documented adapter"),
    (50, "Data science and data engineering", "SpreadsheetBench Verified", "Programmatic spreadsheet manipulation", "H", "spreadsheetbench-verified", ""),
]


def main():
    out = "analysis/task-screening/data/benchmark_registry.csv"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "category", "benchmark", "capability", "integration", "harbor_adapter", "notes"])
        w.writerows(ROWS)
    print(f"wrote {out} ({len(ROWS)} benchmarks)")


if __name__ == "__main__":
    main()
