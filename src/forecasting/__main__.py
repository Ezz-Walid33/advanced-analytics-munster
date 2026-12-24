"""Report whether the supplied load-profile workbook is ready for analysis."""

from pathlib import Path

from forecasting.data import load_profiles


def main() -> None:
    workbook = Path("data/raw/load_profiles.xlsx")
    profiles = load_profiles(workbook)
    observed = int(profiles.notna().to_numpy().sum())
    print(
        f"Workbook structure is valid: {len(profiles)} intervals, "
        f"{len(profiles.columns)} customers, {observed} measured readings."
    )
    if observed == 0:
        print(
            "The workbook is still an empty template. Add measured values "
            "before forecasting or evaluation."
        )


if __name__ == "__main__":
    main()
