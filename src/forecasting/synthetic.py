"""Generate a clearly labelled synthetic workbook mirroring the blank template."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np
from openpyxl import Workbook, load_workbook

GENERATOR_VERSION = "1.0.0"
DEFAULT_SEED = 20260101
SYNTHETIC_DIR = Path("data/synthetic")
DEFAULT_TEMPLATE = Path("data/raw/load_profiles.xlsx")
DEFAULT_OUTPUT = SYNTHETIC_DIR / "load_profiles_synthetic.xlsx"
SYNTHETIC_NOTICE = (
    "SYNTHETIC DATA: All load and weather values in this workbook are "
    "fabricated for obfuscated workflow development. They are not measured "
    "values, forecasts, or evaluation results."
)
EXPECTED_SHEETS = (
    "Load profiles",
    "Climate zone",
    "Explanations of the columns",
)
FEATURE_KEYWORDS = ("radiation", "temperature", "wind")


class SyntheticDataError(ValueError):
    """Raised when the template layout or synthetic output location is invalid."""


@dataclass(frozen=True)
class TemplateStructure:
    """Structural metadata read from the template without touching measurements."""

    sheet_names: tuple[str, ...]
    load_metadata: tuple[tuple[object, ...], ...]
    climate_metadata: tuple[tuple[object, ...], ...]
    explanations: tuple[tuple[object, ...], ...]
    load_timestamps: tuple[datetime, ...]
    climate_timestamps: tuple[datetime, ...]
    load_value_columns: tuple[int, ...]
    climate_value_columns: tuple[tuple[int, str, str], ...]
    spacer_columns: tuple[int, ...]


def _padded(row: tuple[object, ...], width: int) -> tuple[object, ...]:
    return row + (None,) * (width - len(row))


def _timestamps(rows) -> tuple[datetime, ...]:
    result = tuple(row[0] for row in rows)
    if not result or not all(isinstance(value, datetime) for value in result):
        raise SyntheticDataError("Every data row must start with a valid timestamp.")
    return result


def _classify_feature(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    label = value.lower()
    for keyword in FEATURE_KEYWORDS:
        if keyword in label:
            return keyword
    return None


def read_template_structure(path: str | Path) -> TemplateStructure:
    """Read only sheet names, metadata rows, column positions, and timestamps."""
    workbook = load_workbook(Path(path), read_only=True, data_only=True)
    try:
        sheet_names = tuple(workbook.sheetnames)
        if set(sheet_names) != set(EXPECTED_SHEETS):
            raise SyntheticDataError(
                "The template must contain the 'Load profiles', 'Climate zone', "
                "and 'Explanations of the columns' sheets."
            )

        load_sheet = workbook["Load profiles"]
        climate_sheet = workbook["Climate zone"]
        explanations_sheet = workbook["Explanations of the columns"]

        load_meta = tuple(
            _padded(row, load_sheet.max_column or 0)
            for row in load_sheet.iter_rows(min_row=1, max_row=3, values_only=True)
        )
        climate_meta = tuple(
            _padded(row, climate_sheet.max_column or 0)
            for row in climate_sheet.iter_rows(min_row=1, max_row=4, values_only=True)
        )
        explanations = tuple(
            _padded(row, explanations_sheet.max_column or 0)
            for row in explanations_sheet.iter_rows(values_only=True)
        )
        load_timestamps = _timestamps(
            load_sheet.iter_rows(min_row=4, max_col=1, values_only=True)
        )
        climate_timestamps = _timestamps(
            climate_sheet.iter_rows(min_row=5, max_col=1, values_only=True)
        )
    finally:
        workbook.close()

    if (
        load_meta[0][0] != "Customer number"
        or load_meta[1][0] != "Climate zone"
        or load_meta[2][0] != "Unit"
    ):
        raise SyntheticDataError("Unexpected 'Load profiles' metadata rows.")
    if (
        climate_meta[0][0] != "Climate zone"
        or climate_meta[1][0] != "Merkmal"
        or climate_meta[3][0] != "Unit"
    ):
        raise SyntheticDataError("Unexpected 'Climate zone' metadata rows.")
    if load_timestamps != climate_timestamps:
        raise SyntheticDataError(
            "The 'Load profiles' and 'Climate zone' timestamp sequences must match."
        )

    load_value_columns = tuple(
        index
        for index in range(1, len(load_meta[0]))
        if load_meta[0][index] is not None
    )
    if (
        not load_value_columns
        or load_value_columns != tuple(range(1, len(load_value_columns) + 1))
        or any(load_meta[2][index] != "kW" for index in load_value_columns)
    ):
        raise SyntheticDataError(
            "Customer columns must be contiguous numeric columns with unit kW."
        )

    climate_value_columns: list[tuple[int, str, str]] = []
    spacer_columns: list[int] = []
    for index in range(1, len(climate_meta[0])):
        kind = _classify_feature(climate_meta[2][index])
        zone = climate_meta[0][index]
        if kind is None:
            if climate_meta[3][index] is not None:
                raise SyntheticDataError("A spacer column must not declare a unit.")
            spacer_columns.append(index)
            continue
        if not isinstance(zone, str) or climate_meta[3][index] is None:
            raise SyntheticDataError("Every weather column needs a zone and a unit.")
        climate_value_columns.append((index, kind, zone))
    if not climate_value_columns:
        raise SyntheticDataError("No weather columns were found in the template.")

    return TemplateStructure(
        sheet_names=sheet_names,
        load_metadata=load_meta,
        climate_metadata=climate_meta,
        explanations=explanations,
        load_timestamps=load_timestamps,
        climate_timestamps=climate_timestamps,
        load_value_columns=load_value_columns,
        climate_value_columns=tuple(climate_value_columns),
        spacer_columns=tuple(spacer_columns),
    )


def diurnal_factor(hour: float, peak_hour: float = 18.0) -> float:
    """Return a hand-checkable diurnal shape in [0.35, 1.0] peaking at peak_hour."""
    return 0.35 + 0.65 * (
        0.5 + 0.5 * math.cos(2 * math.pi * (hour - peak_hour) / 24.0)
    )


def weekday_factor(weekday: int) -> float:
    """Return the weekday/weekend demand multiplier for a Python weekday index."""
    if weekday not in range(7):
        raise ValueError("weekday must be in 0..6")
    return 1.0 if weekday < 5 else 0.82


def seasonal_factor(day_of_year: int) -> float:
    """Return a winter-peaking annual multiplier centred on mid-January."""
    return 1.0 + 0.12 * math.cos(2 * math.pi * (day_of_year - 15) / 365.0)


def _hour_of(timestamp: datetime) -> float:
    return timestamp.hour + timestamp.minute / 60.0 + timestamp.second / 3600.0


@dataclass
class SyntheticSeries:
    """Produce reproducible synthetic load and weather values from a seed."""

    structure: TemplateStructure
    seed: int
    rng: np.random.Generator = field(init=False)
    load_noise: list[float] = field(init=False)
    _zones: list[str] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.rng = np.random.default_rng(self.seed)
        self.load_noise = [0.0] * len(self.structure.load_value_columns)
        self._zones = sorted({zone for _, _, zone in self.structure.climate_value_columns})

    def load_row(self, timestamp: datetime) -> list[float]:
        hour = _hour_of(timestamp)
        weekday = weekday_factor(timestamp.weekday())
        season = seasonal_factor(timestamp.timetuple().tm_yday)
        values: list[float] = []
        for index in range(len(self.structure.load_value_columns)):
            peak = 17.0 + (index % 5) * 0.5
            scale = 2.0 + 0.45 * (index % 7)
            base = scale * diurnal_factor(hour, peak) * weekday * season
            self.load_noise[index] = (
                0.8 * self.load_noise[index]
                + float(self.rng.normal(0.0, 0.04 * base))
            )
            values.append(round(max(0.0, base + self.load_noise[index]), 3))
        return values

    def weather_row(self, timestamp: datetime) -> list[float | None]:
        hour = _hour_of(timestamp)
        day = timestamp.timetuple().tm_yday
        width = max(
            (index for index, _, _ in self.structure.climate_value_columns),
            default=0,
        ) + 1
        values: list[float | None] = [None] * width
        for index, kind, zone in self.structure.climate_value_columns:
            zone_position = self._zones.index(zone)
            if kind == "radiation":
                if 6.0 <= hour < 18.0:
                    daylight = math.sin(math.pi * (hour - 6.0) / 12.0)
                    summer = 0.45 + 0.55 * (
                        0.5 - 0.5 * math.cos(2 * math.pi * (day - 15) / 365.0)
                    )
                    zone_factor = 0.95 + 0.02 * zone_position
                    noise = float(self.rng.normal(0.0, 20.0))
                    values[index] = round(
                        max(0.0, 900.0 * daylight * summer * zone_factor + noise), 2
                    )
                else:
                    values[index] = 0.0
            elif kind == "temperature":
                annual = -12.0 * math.cos(2 * math.pi * (day - 15) / 365.0)
                daily = -4.0 * math.cos(2 * math.pi * (hour - 15.0) / 24.0)
                zone_offset = -1.5 + 0.5 * zone_position
                noise = float(self.rng.normal(0.0, 0.6))
                values[index] = round(10.0 + annual + daily + zone_offset + noise, 2)
            elif kind == "wind":
                gust = float(self.rng.gamma(2.0, 0.8))
                zone_offset = 0.1 * zone_position
                values[index] = round(
                    max(
                        0.0,
                        2.0
                        + 1.0 * math.sin(2 * math.pi * (hour + 3.0) / 24.0)
                        + gust
                        + zone_offset,
                    ),
                    2,
                )
        return values

    def rows(self):
        """Yield aligned load and weather rows with their shared timestamp."""
        for timestamp in self.structure.load_timestamps:
            yield timestamp, self.load_row(timestamp), self.weather_row(timestamp)


def validate_synthetic_output(path: str | Path, synthetic_root: str | Path) -> Path:
    """Require the output to stay inside the synthetic directory and be labelled."""
    resolved_root = Path(synthetic_root).resolve()
    resolved = Path(path).resolve()
    try:
        resolved.relative_to(resolved_root)
    except ValueError as exc:
        raise SyntheticDataError(
            "Synthetic output must be written inside the synthetic directory."
        ) from exc
    if "raw" in resolved.parts:
        raise SyntheticDataError("Synthetic output must not be written under data/raw/.")
    if resolved.suffix.lower() != ".xlsx" or "synthetic" not in resolved.stem.lower():
        raise SyntheticDataError(
            "The synthetic workbook filename must contain 'synthetic' and end with .xlsx."
        )
    return resolved


def generate_synthetic_workbook(
    template: str | Path,
    output: str | Path = DEFAULT_OUTPUT,
    seed: int = DEFAULT_SEED,
    synthetic_root: str | Path = SYNTHETIC_DIR,
) -> Path:
    """Write a labelled synthetic workbook mirroring the template's two data sheets."""
    output_path = validate_synthetic_output(output, synthetic_root)
    structure = read_template_structure(template)
    series = SyntheticSeries(structure, seed)
    workbook = Workbook(write_only=True)

    load_sheet = workbook.create_sheet("Load profiles")
    for metadata_row in structure.load_metadata:
        load_sheet.append(metadata_row)
    trailing = len(structure.load_metadata[0]) - 1 - len(structure.load_value_columns)
    for timestamp, loads, _ in series.rows():
        load_sheet.append([timestamp, *loads, *([None] * trailing)])

    climate_sheet = workbook.create_sheet("Climate zone")
    for metadata_row in structure.climate_metadata:
        climate_sheet.append(metadata_row)
    climate_width = len(structure.climate_metadata[0])
    for timestamp, _, weather in series.rows():
        row = list(weather) + [None] * (climate_width - len(weather))
        for spacer in structure.spacer_columns:
            row[spacer] = None
        climate_sheet.append([timestamp, *row[1:]])

    explanations = workbook.create_sheet("Explanations of the columns")
    for explanation_row in structure.explanations:
        explanations.append(explanation_row)
    explanations.append([SYNTHETIC_NOTICE])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)

    manifest = {
        "synthetic": True,
        "seed": seed,
        "generator_version": GENERATOR_VERSION,
        "notice": SYNTHETIC_NOTICE,
        "template_structure": {
            "sheet_names": list(structure.sheet_names),
            "intervals": len(structure.load_timestamps),
            "first_timestamp": structure.load_timestamps[0].isoformat(),
            "last_timestamp": structure.load_timestamps[-1].isoformat(),
            "customer_columns": len(structure.load_value_columns),
            "weather_columns": len(structure.climate_value_columns),
            "spacer_columns": len(structure.spacer_columns),
        },
    }
    manifest_path = output_path.with_name(f"{output_path.stem}.manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return output_path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Generate a clearly labelled synthetic workbook from the blank template."
    )
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args(argv)
    output = generate_synthetic_workbook(args.template, args.output, args.seed)
    print(
        f"Wrote synthetic workbook {output} with seed={args.seed}; "
        "values are fabricated, not measurements."
    )


if __name__ == "__main__":
    main()
