# Load data

## Purpose

Define how the project reads and safeguards the supplied 15-minute load-profile
workbook.

## Requirements

### Requirement: Read load-profile workbook

The system SHALL load the `Load profiles` worksheet using the first three rows
as metadata, the first column as timestamps, and the remaining identified
customer columns as numeric readings. It SHALL preserve timestamp row order
and repeated local timestamps.

#### Scenario: Valid profile worksheet

- **WHEN** a workbook contains parseable timestamps and identified customer columns
- **THEN** the system returns a timestamp-indexed table with one column per customer
- **AND** blank readings remain missing values
- **AND** repeated timestamps remain in their original row order

#### Scenario: Invalid timestamp

- **WHEN** a data row contains a value that cannot be parsed as a timestamp
- **THEN** the system reports a workbook-format error

#### Scenario: Invalid reading

- **WHEN** a nonblank load reading is not numeric
- **THEN** the system reports a workbook-format error instead of silently treating it as missing

### Requirement: Reject unusable data before forecasting

The system SHALL prevent a forecast or model evaluation from running when no
load measurements are present.

#### Scenario: Empty template

- **WHEN** every customer reading is blank
- **THEN** the system reports that measured values are required before forecasting
