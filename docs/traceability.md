# Requirement-to-test traceability

| Requirement | Scenario | Test |
|---|---|---|
| Read load-profile workbook | Read timestamps and customer readings while retaining blank readings as missing | `tests/test_data.py::test_loads_customer_values_and_preserves_blank_readings` |
| Read load-profile workbook | Preserve repeated local timestamps in source row order | `tests/test_data.py::test_preserves_repeated_local_timestamps_in_source_order` |
| Read load-profile workbook | Reject malformed timestamps | `tests/test_data.py::test_rejects_unparseable_timestamps` |
| Read load-profile workbook | Reject nonnumeric nonblank readings | `tests/test_data.py::test_rejects_non_numeric_load_readings` |
| Reject unusable data before forecasting | Refuse to forecast from an all-blank template | `tests/test_data.py::test_empty_template_cannot_be_used_for_forecasting` |

Add every new requirement/scenario and its test when an OpenSpec change is
approved. Keep these links synchronized with the archived specifications.
