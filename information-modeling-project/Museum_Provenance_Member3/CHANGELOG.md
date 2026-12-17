# Changelog

| Problem | Why it matters | Correction |
|---|---|---|
| LOAN was missing from the logical model and the test fixture. | The model contradicted the diagrams and the shared 17-table model. | loan table, sample loan and tests added. |
| start_event_id and end_event_id could reference a loan or restoration. | Only an acquisition moves ownership. | Foreign keys now reference acquisition, plus a composite key so the event concerns the same object. |
| Q1 reported a definite gap when a period had an unknown start. | A period with no known start may cover those years. | Unknown start is open-ended; uncertain cases move to Q1P. |
| Q1 results depended on the database when all dates were unknown. | PostgreSQL and MariaDB sort NULL differently. | NULL bounds are replaced before sorting. |
| A Q&A answer said counting missing years would give 5 for the vase. | The vase is missing 1940–1945, which is 6 years. | Answer corrected; missing_years column added. |
| SQL ran on MySQL/MariaDB only. | The shared logical model declares PostgreSQL. | PostgreSQL scripts added; MariaDB variant kept. |
| Three SQL dialects across the team (SQL Server, PostgreSQL, MariaDB/SQLite). | The team needed one common DBMS for the demo and the final package. | All scripts converted to SQL Server T-SQL (one `sql/` folder) and re-run with `tests/run_tests.py`: 42 of 42 passed. The deferred trigger became delete triggers plus check C1 (SQL Server has no deferred triggers); UNIQUE on nullable columns became filtered unique indexes. |
| The fixture differed from the shared model (holder, claim columns, subtype tables). | Passing tests did not show compatibility. | Test schema now follows the shared logical model. |
| Subtype rows did not have to match party_type or event_type. | An institution could be stored as a person. | Discriminator columns with composite foreign keys. |
| The guide contained Arabic notes. | The submission must be in English. | Translated into English. |

Other changes:

- Added checks: start_from <= end_to; ongoing periods have no end event; start and end events differ.
- Added Q1P (possible gaps), gap_position and missing_years; Q1 keeps the team's gap rule and expected four rows.
- Q4 and Q6 logic unchanged. Q8 now also lists event ids and conservator names.
- Added integration queries for parts at different institutions and contradictory claim pairs.
- Added three logical diagrams; conceptual diagrams unchanged apart from the footnote.
- Added native PPTX slides and rewrote the documentation.
- The original guide is replaced by docs/Member3_Technical_Documentation.pdf.

Evidence: the original Q1 was run on the new edge cases. It listed the unknown-start case (T08) as a definite gap on both databases, and the all-unknown case (T12) on PostgreSQL only.
