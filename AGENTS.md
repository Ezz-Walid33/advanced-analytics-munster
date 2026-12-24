# Project rules

## Purpose and data

- This is an energy-demand analysis project using 15-minute load profiles and
  weather data grouped by climate zone.
- Raw and processed data belong under `data/`, which is ignored by Git.
- Do not read, print, summarize, or send files in `data/` to an AI provider.
  Use synthetic fixtures for tests. Ask the user before any operation that
  would disclose partner data.
- The supplied workbook is currently a blank template. Never invent
  measurements, forecasts, evaluation results, references, or control-log
  findings.

## Development

- Put production Python code in `src/forecasting/` and pytest tests in
  `tests/`.
- Use an approved OpenSpec change before adding a project capability. Review
  the specification and tasks before implementation.
- Every OpenSpec scenario needs a focused test with an independently known
  expected result. Include relevant edge cases.
- Run `python -m pytest -q` and review `git diff` before presenting a change.
- Do not commit, push, archive an OpenSpec change, or accept a result without
  the user's review and approval. Never push to a remote.
- Record only checks actually performed in `docs/control-log.md`; do not
  manufacture evidence or decisions.

## Forecasting safeguards

- Keep training and evaluation periods chronological; do not leak holdout
  observations into fitting or parameter selection.
- Check forecast horizon alignment, missing values, time-index alignment, and
  error-measure definitions (especially zero-valued demand).
- Independently verify core calculations with hand-computable examples or a
  trusted reference implementation.
- Do not choose a forecast horizon, customer scope, missing-data treatment, or
  model based on assumptions. Propose the decision for user review.
