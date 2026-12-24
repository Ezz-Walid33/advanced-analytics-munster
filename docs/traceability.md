# Requirement-to-test traceability

| Requirement | Scenario | Test |
|---|---|---|
| Read load-profile workbook | Read timestamps and customer readings while retaining blank readings as missing | `tests/test_data.py::test_loads_customer_values_and_preserves_blank_readings` |
| Read load-profile workbook | Preserve repeated local timestamps in source row order | `tests/test_data.py::test_preserves_repeated_local_timestamps_in_source_order` |
| Read load-profile workbook | Reject malformed timestamps | `tests/test_data.py::test_rejects_unparseable_timestamps` |
| Read load-profile workbook | Reject nonnumeric nonblank readings | `tests/test_data.py::test_rejects_non_numeric_load_readings` |
| Reject unusable data before forecasting | Refuse to forecast from an all-blank template | `tests/test_data.py::test_empty_template_cannot_be_used_for_forecasting` |
| Mirror the template layout without modifying it | Both data sheets match template structure | `tests/test_synthetic.py::test_generated_workbook_mirrors_template_structure` |
| Mirror the template layout without modifying it | Template is never altered or used as a data source | `tests/test_synthetic.py::test_template_measurement_cells_do_not_affect_output` |
| Generate deterministic, physically plausible synthetic values | Reproducibility from a fixed seed | `tests/test_synthetic.py::test_seeded_values_are_reproducible_and_seed_sensitive` |
| Generate deterministic, physically plausible synthetic values | Values respect units and physical bounds | `tests/test_synthetic.py::test_values_respect_units_and_physical_bounds` |
| Isolate and label synthetic outputs | Synthetic output and provenance | `tests/test_synthetic.py::test_manifest_labels_synthetic_provenance` |
| Isolate and label synthetic outputs | Downstream loader accepts synthetic observations | `tests/test_synthetic.py::test_existing_loader_accepts_synthetic_workbook` |

Additional focused tests: `tests/test_synthetic.py::test_reads_structure_without_reading_measurement_cells`,
`test_rejects_unexpected_template_layout`, `test_factors_match_hand_calculated_values`,
`test_refuses_output_outside_synthetic_directory`, and
`test_cli_writes_synthetic_output_with_seed`.

Add every new requirement/scenario and its test when an OpenSpec change is
approved. Keep these links synchronized with the archived specifications.
