# Global Vaccination Analytics engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-coverage-explorer.vercel.app/) · [Health](https://ishank-coverage-explorer.vercel.app/api/health)

The [notebook](docs/Global_Vaccination_Analytics.ipynb) contains seven displayed query results. `explorer/prepare.py` copies 84 displayed rows into an immutable SQLite release. The documentation site and the query API have separate build paths.

The following work is planned. Complete each phase’s acceptance checks before promoting the next release.

## Phase 1 · Immediate hardening and technical debt

- [x] Replace the fixed `cells[118:125]` slice and last-output assumption in `explorer/prepare.py` with stable notebook metadata, explicit table selection and expected column definitions per report.
- [x] Reject duplicate identifiers and missing tables with actionable messages. Make truncation markers visible as metadata. Validate in a temporary database before replacing the release artifact.
- [x] Have `explorer/main.py` check both report metadata and row counts at startup. Define a case-insensitive filter over cell values so JSON punctuation cannot produce a spurious match.

**Acceptance** Reorder notebook cells and reproduce all seven tables. The current snapshot must account for the 84 displayed rows. Removing a table stops publication and preserves the last good release.

**Phase 1 verification** — Hardened notebook table selection, validated row counts and handled missing tables before publication. Notebook export regression, release build and live API checks.

## Phase 2 · Production infrastructure and CI/CD

- [x] Update the GitHub Actions workflow in `.github/workflows/deploy-docs.yml` to include the repository’s actual default branch. Run read-only pull request checks for Ruff, parser tests and `python -m mkdocs build --strict` before the Pages write job.
- [x] Add a multi-stage Dockerfile. Build the release with Beautiful Soup and the saved notebook, then copy only the generated application, database and runtime dependencies to a non-root image. Mount the database read-only in `docker-compose.yml`.
- [x] Publish the generated API directory to Vercel preview independently of MkDocs. Record the notebook revision alongside the SQLite artifact and retain the previous matched release for rollback.

**Acceptance** From a clean checkout without source workbooks, build both targets. Test all seven report IDs and an unknown ID returning 404. Verify that no notebook or source workbook is served by the API.

**Phase 2 verification**

Actions built strict MkDocs and a separate read-only API image from the saved notebook. Container checks covered all seven reports, an unknown ID and the blocked notebook path. The protected preview and production served the report API. Confirm retention of the prior Vercel deployment before any rollback.

The release used the Vercel CLI. The optional Actions deployment job still needs repository settings and a production token.

## Phase 3 · Observability and benchmarking

- [ ] Emit structured build logs with report ID, row count, column checks, source revision and extraction duration. Log only request timings and result sizes at runtime.
- [ ] Benchmark exact regional matches, mixed-case country names, empty filters and missing values. Compare row sets and column order to reviewed notebook excerpts. Flag failed refreshes and stale source revisions separately from HTTP failures.

**Acceptance** Every reference filter returns the expected cells. A stale snapshot raises a warning with its revision. A missing report fails readiness.

## Phase 4 · Advanced feature expansion

- [ ] Expose the source query, year coverage, reporting population and truncation state beside each result in `explorer/index.html`.
- [ ] Offer CSV exports of filtered rows with provenance and clearly scoped regional comparisons. Require complete authorized source tables and matching denominators before adding population-wide aggregates.

**Acceptance** Export and re-import each reference view without changing values. Incompatible time periods and missing denominator metadata disable the comparison with an explanation.
