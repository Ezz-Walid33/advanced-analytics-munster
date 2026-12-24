# Energy Load Forecasting

A Python project for analysing and forecasting anonymised 15-minute electricity
load profiles and, when appropriate, related climate-zone weather data.

## Current status

The supplied workbook is a template: its timestamps and customer/weather
columns are present, but its measurement cells are blank. This project can
validate and profile the load-profile sheet; it intentionally does not produce
forecasts, scores, or business conclusions until measured values are supplied
and a forecasting approach is specified and verified.

The original workbook belongs in `data/raw/load_profiles.xlsx`. Keep raw and
processed partner data out of Git and do not send it to an AI provider unless
that provider is approved for the data. Because `data/` is ignored, a fresh
clone/ZIP copy will not contain the workbook: create `data/raw/` and place an
approved copy there before running `python -m forecasting`. The synthetic
pytest tests do not require the partner workbook.

## Windows setup (PowerShell)

From the repository folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pytest -q
python -m forecasting
```

If PowerShell blocks activation, enable local scripts for your user once with
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then open a new terminal.
Alternatively, run commands with `.\.venv\Scripts\python.exe` without activating
the environment.

`python -m forecasting` checks the workbook at
`data/raw/load_profiles.xlsx`. It reports the available interval/customer
counts and the number of measured values. An all-blank template is reported as
such; no model is run.

## Project workflow

1. Review the project rules in `AGENTS.md` and the requirements in
   `openspec/specs/`.
2. In OpenCode, use `/openspec-explore` to resolve the open analysis decisions,
   then `/openspec-propose <change-name>`. Review the proposal, scenarios, and
   tasks; validate with `openspec validate --all --strict` before any code is
   written.
3. Use `git switch -c <change-name>` for each approved change. Implement only
   after review (current workflow: `/openspec-apply-change`), then inspect the
   diff and run `python -m pytest -q`. Archive only after verification with
   `/openspec-archive-change`.
4. Independently check forecasts and error measures. Record real checks and
   decisions in `docs/control-log.md`; map requirements to tests in
   `docs/traceability.md`.
5. Draft the 1-2 page exposé from `paper/expose-template.md`, keep the final
   paper in `paper/`, and export key agent sessions to `docs/sessions/`.

## Workbook layout and analysis decisions

See `docs/data-dictionary.md` for the supplied workbook structure. The dataset
is a multi-year 15-minute series with 12 load-profile columns (kW) and weather
columns grouped by climate zone. The analysis still needs an approved choice
of forecast target(s), horizon, evaluation split, baseline/model comparison,
missing-value policy, and business question. Do not select these after looking
at forecast scores.

## Submission reminder

The assessment brief asks for a ZIP of the Git repository **including its
`.git` history**, passing pytest/OpenSpec validation, completed control-log and
traceability evidence, exported key sessions, and a paper PDF of at most eight
pages (appendix excluded). See `paper/README.md` and
`docs/submission-checklist.md`; the supplied seminar assessment PDF is the
source of truth.
