# Supplied workbook

The supplied workbook is a schema/template, not a populated observations file.
Its numeric measurement cells are blank. Keep it under `data/raw/`; that entire
directory is excluded from Git.

## `Load profiles` sheet

- Rows 1-3 hold metadata: customer identifiers, assigned climate zones, and
  units (`kW`).
- Column A from row 4 onward contains timestamps at 15-minute intervals.
- Columns B-M are customer load readings for customer identifiers 1-12.
- Column N contains a note, not a customer measurement.

The loader uses the first three metadata rows, returns a timestamp-indexed
DataFrame with `customer_<id>` columns, and preserves empty readings as missing
values. It rejects malformed timestamps and nonnumeric nonblank readings.
Repeated local clock times occur around autumn clock changes; the loader
preserves source row order and repeated timestamps rather than sorting or
discarding them. Decide how to disambiguate local times (for example, with the
source timezone or a UTC conversion) before fitting time-series models.

## `Climate zone` sheet

The workbook also has weather columns grouped into climate zones A-G, with
global radiation (`W/m²`), temperature (`°C`), and wind (`m/s`). These columns
are not yet loaded or joined to customer readings. Specify and test that
integration in a reviewed OpenSpec change before using weather as a predictor.

## Synthetic stand-in workbook

`python -m forecasting.synthetic` generates
`data/synthetic/load_profiles_synthetic.xlsx` plus a companion manifest from the
blank template, mirroring both data sheets' metadata, column layout, and exact
timestamp sequence (including DST duplicates and gaps). Every load and weather
value is **fabricated** from a fixed seed for obfuscated workflow development.

The values are not measured demand or weather, not forecasts, and not evaluation
results. Do not use them to select a model, set a forecast horizon, or support a
business conclusion. `data/` is excluded from Git and the template in
`data/raw/` is never modified.

## Decisions that still need evidence

The empty template cannot support model fitting, scores, plots of measured
demand, or business recommendations. Once populated, first agree the business
question, customer/aggregation scope, forecast horizon, chronological
train/test split, treatment of missing intervals, candidate baselines/models,
and suitable error measures. Record the rationale in the specification and
verify core calculations independently.
