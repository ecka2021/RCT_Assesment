## Copilot instructions — RCT_Assessment

Purpose: help an AI coding assistant quickly be productive editing, extending, and running this randomized-control-trial codebase.

Key project layout (discoverable):
- `Raw data/` — raw CSV inputs: `school_visits_log.csv`, `schools.csv`, `student_baseline.csv`, `student_follow_ups.csv`.
- `cleaned_data/` — expected place for processed datasets used by analyses and tables.
- `code/` — analysis scripts. Notable filenames: `data_cleaning.py`, `analysis.py`, `tables.py`, `visualizations.py`, `balance_checks.py`, `heterogeneity_analysis.py`, `master_script.py`.
- `report/` — outputs (figures/tables) and narrative (not prescriptively structured).

Observed project conventions and patterns (from filenames & structure):
- Single-purpose script files in `code/`: each file implements one pipeline step (cleaning, analysis, table generation, plotting).
- Data flow convention (inferred from names): `Raw data/` -> `code/data_cleaning.py` -> `cleaned_data/` -> `analysis/tables/visualizations`.
- Filenames are the primary contract: to add new pipeline steps add a new script in `code/` and wire it into `master_script.py`.

Developer workflow (how to run & assumptions):
- There is no `requirements.txt` or environment file in the repo. Assume typical scientific-Python deps (pandas, numpy, matplotlib/seaborn, statsmodels). Add a `requirements.txt` if you create or run scripts.
- Run scripts from the repository root. Example (zsh):
  - Create & activate venv:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install pandas numpy matplotlib seaborn statsmodels
    ```
  - Run the main pipeline (convention):
    ```bash
    python3 code/master_script.py
    ```
  If `master_script.py` is empty or not orchestrating, run sub-scripts directly:
    ```bash
    python3 code/data_cleaning.py
    python3 code/analysis.py
    ```

Project-specific notes for editing and adding code:
- Use relative paths under the repo root when reading/writing data. Prefer `Raw data/` for inputs and `cleaned_data/` for outputs.
- If you add long-running or stateful steps, write outputs to `cleaned_data/` with clear filenames (e.g. `cleaned_data/student_baseline_clean.csv`) so downstream scripts can be deterministic.
- Keep functions small and script-level orchestration minimal — follow the existing single-responsibility naming convention (`tables.py` -> table generation, `visualizations.py` -> plotting).

Important integration points to inspect when modifying behavior:
- `Raw data/` CSVs — schema changes here are the most common source of breakage.
- `cleaned_data/` — consumers expect stable filenames. Avoid changing output names silently.
- `code/tables.py` and `code/visualizations.py` — these create deliverables for `report/`; check references to columns and file names.

What’s missing and how to proceed safely (explicit guidance to an AI):
- There is no test harness or requirements file in the repo. Before making changes that run the pipeline, create a `requirements.txt` and a small smoke test that loads one cleaned CSV and checks expected columns.
- If you detect an empty script (several `code/*.py` files are currently empty), open an issue/PR and add a short comment header describing expected behavior rather than implementing large new features without review.

Examples from the codebase (how to locate patterns):
- To find inputs: open `Raw data/student_baseline.csv` and `Raw data/student_follow_ups.csv`.
- To add a new analysis: implement the logic in `code/heterogeneity_analysis.py` and call it from `code/master_script.py` or document how to run it directly.

Style & PR guidance for AI edits:
- Keep changes minimal and well-scoped. For new files, add a short README snippet or header comment describing purpose, inputs, and outputs.
- Prefer non-destructive edits to data files; write new cleaned outputs instead of overwriting unless explicitly requested.

Assumptions made by these instructions:
- Many `code/` files are present but empty; the structure and file names are used as the primary source of truth. If you have additional local context (tests, CI), update these instructions.

If anything below is unclear or missing (e.g., expected Python packages, exact entrypoint), tell me which piece is unclear and I will update this guidance. 

---
Please review the commands and the dependency assumptions. I can add an explicit `requirements.txt` and a tiny smoke test next if you want.
