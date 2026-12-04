
Create some test notebooks that verify the pipeline works correctly. You can run these in Databricks after the pipeline finishes. Most of the output (pass/fail results, row counts, schema checks) shows up in the notebook outputs, so you can now look at them.

- [test_pipeline.ipynb](test_pipeline.ipynb) is the main integration test. It runs 8 checks: Silver and Gold tables exist, schemas are correct, no duplicates in air_quality and weather tables, rankings have both weekly and monthly periods, and lineage has 14 transformations. All 8 pass.

- [test_contracts.ipynb](test_contracts.ipynb) validates the 7 YAML data contracts against the actual data in Delta tables. Checks that column types match, values are within the contract bounds, etc.

- [test_ingestion.ipynb](test_ingestion.ipynb) tests each of the 5 ingestion sources independently. Checks that Bronze tables exist and have the expected number of rows and columns.

- [test_data_quality.ipynb](test_data_quality.ipynb) is a simpler version of [code/quality/expectations.ipynb](../code/quality/expectations.ipynb). It runs 9 basic range and null checks using plain pandas instead of Great Expectations.
