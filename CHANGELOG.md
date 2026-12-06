# Changelog

All notable changes to **persian_calendar** (Persian Calendar / ERPNext Extensions Jalali support) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.5] — 2026-12-06

### Fixed

- **Trends reports under Jalali Business Calendar (ERPNext ≥16.60 QB):** Jalali
  `period_wise_columns_query` now returns Query Builder select terms instead of a
  raw SQL string. Star-unpacking the old string produced
  `Unknown column 'tabPurchase Order.S'` (e.g. Purchase Order Trends).
- **Financial Statements API (ERPNext 16.62+):** `get_period_list` adapter accepts
  and forwards `split_on_fiscal_year` so Profit and Loss / Balance Sheet no longer
  TypeError when calendar patches are active.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.63.1 |
| ERPNext | 16.62.0 |

See [`docs/RELEASE_2_1_5.md`](docs/RELEASE_2_1_5.md).

## [2.1.4] — 2026-11-21

### Fixed

- **List View date filters under Jalali (Frappe ≥16.60):** The Jalali air-datepicker
  compatibility shim now implements `destroy()` and a working `selectDate()` that
  commits Gregorian values via `set_value`. This restores compatibility with the
  new Frappe filter panel (`destroy_calendar`, mobile/filter-sheet date picking).
- Air-datepicker cleanup no longer destroys DateRange / filter-panel pickers
  (Date filters default to **Between** → DateRange).
- DateRange values typed as Jalali are normalized to Gregorian on parse/get_value.
- Gregorian calendar mode and Query Report / form date pickers remain unchanged.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.60.2 |
| ERPNext | 16.60.0 |

See [`docs/RELEASE_2_1_4.md`](docs/RELEASE_2_1_4.md).

## [2.1.3] — 2026-11-04

### Fixed

- **Report View export failure:** The Report View `_export_query` wrapper now
  removes `export_dates_as_jalali` from `form_params` after reading it, so Frappe
  v16 no longer forwards that unsupported key into `DatabaseQuery.execute(**form_params)`.
  This fixed Stock Entry (and other DocType) CSV/Excel Report View exports that
  failed with `TypeError` (often masked by a secondary `BrokenPipeError`).
- Jalali ON and Gregorian OFF Report View date export behavior is preserved.
- Report View patch marker bumped to v4 so workers rebind the wrapper.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.54.0 |
| ERPNext | 16.53.0 |

See [`docs/RELEASE_2_1_3.md`](docs/RELEASE_2_1_3.md).

## [2.1.2] — 2026-11-03

### Fixed

- **Report export Datetime / date+time columns:** Jalali conversion now covers
  Datetime metadata, ISO datetimes with fractional seconds and timezone offsets
  (`Z`, `±HH:MM`), timezone-aware Python datetimes, midnight timestamps, and
  incomplete column metadata (`None` / `Data`) when values are temporal objects
  or ISO strings on date-like fieldnames (e.g. Stock Ledger `date`).
- Time-only values (`Time`, `timedelta`, `HH:MM:SS`) remain unchanged.
- Ambiguous locale date strings remain unchanged.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.54.0 |
| ERPNext | 16.53.0 |

See [`docs/RELEASE_2_1_2.md`](docs/RELEASE_2_1_2.md).

## [2.1.1] — 2026-10-20

### Added

- **Report Export — Export dates as Jalali:** Optional per-export checkbox on
  Query Report / Script Report / Report View export dialogs (CSV and Excel).
  Converts only columns with `fieldtype` Date or Datetime. **Jalali is the
  default** (checkbox checked; absent request param → Jalali). Uncheck for
  Gregorian on that export. Does not alter report calculations, filters, or
  shared report result data.
- Data Export / List View Export checkbox defaults aligned to checked for UX
  consistency (Import Jalali remains opt-in).
- Tests: `jalali_support.test_report_export_jalali`.
- Release notes: `docs/RELEASE_2_1_1.md`.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.54.0 |
| ERPNext | 16.53.0 |

See [`docs/RELEASE_2_1_1.md`](docs/RELEASE_2_1_1.md).

## [2.1.0] — 2026-10-20

### Fixed

- **List View / download_template HTTP 500** after Frappe **16.52** / ERPNext **16.51**:
  upstream renamed ``Exporter.add_data_row(doctype, parentfield, doc, rows, row_idx)``
  to ``add_data_row(table_fieldname, doc, rows, row_idx)``. Persian Calendar 2.0.2
  still wrapped the old signature → ``TypeError`` during export. Wrappers now
  detect the installed signature and rebind from stock Frappe source.
- Patch re-apply after Frappe upgrades: versioned patch markers + stock-method
  reload so a broken prior wrap cannot stick across deploys (worker restart still
  required to load new Python).

### Added

- Compatibility tests (`test_frappe_io_compat`) for signature detection, idempotent
  patch apply, download_template smoke, and import Jalali parse flag behavior.
- Release notes: `docs/RELEASE_2_1_0.md`.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.52.0 |
| ERPNext | 16.51.1 |

Gregorian remains default when Jalali is unchecked. No Frappe/ERPNext core edits.

See [`docs/RELEASE_2_1_0.md`](docs/RELEASE_2_1_0.md).

## [2.0.2] — 2026-09-06

### Fixed

- **List View → Export Data:** "Export dates as Jalali" now appears in Frappe's
  standard export dialog and converts Date/Datetime cells when checked.
  Previous attempts failed because (1) `DataExporter` loads lazily via
  `data_import_tools.bundle.js` and was never patched, (2) `dialog.add_field`
  does not exist on Frappe Dialog, and (3) `data_import.Exporter` built rows in
  `__init__` before the Jalali flag was set.
- **download_template:** Aligned with Frappe v16 `order_by` / List sort settings
  while accepting `export_dates_as_jalali` from kwargs or `form_dict`.

### Added

- Shared List View export tests (`test_list_export_jalali`) covering Date,
  Datetime, empty values, Data-field non-conversion, child tables, CSV/Excel,
  and Gregorian default.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.31.0 |
| ERPNext | 16.32.0 |

Gregorian remains the default. Filters and permissions are unchanged. Existing
Data Export page Jalali support is reused (same helpers and flag name).

See [`docs/RELEASE_2_0_2.md`](docs/RELEASE_2_0_2.md).

## [2.0.1] — 2026-07-29

### Fixed

- **Trends reports (Purchase/Sales Invoice Trends and shared family):** Jalali Business
  Calendar companies no longer show Gregorian `Mar`/`Apr`/… column labels while
  aggregating on Jalali `BETWEEN` bounds. Column labels now use Jalali period names
  (Farvardin…Esfand; quarterly/half-yearly spans). Aggregation remains inclusive
  Gregorian date bounds from `BusinessPeriodEngine` — not cosmetic month renames.
- Trends `period_wise_columns_query` now passes report `company` into
  `get_period_date_ranges` for stable multi-company resolution.

### Added

- `format_trends_column_label` presentation helper.
- Contract `trends.period_wise_columns_query` + diagnostics/registry coverage.
- Boundary and label tests for Trends Monthly/Quarterly/Half-Yearly/Yearly.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.31.0 |
| ERPNext | 16.32.0 |

No schema/data migration required from 2.0.0. Gregorian companies retain upstream
Trends behavior. Fixed Asset Register (2.0.0) unchanged.

See [`docs/RELEASE_2_0_1.md`](docs/RELEASE_2_0_1.md).

## [2.0.0] — 2026-08-12

### Added

- Shared period-bound allocation helpers: `find_period_for_date`,
  `find_period_index_for_date`, `aggregate_by_period_bounds`.
- Fixed Asset Register `prepare_chart_data` Business Calendar adapter
  (Jalali → allocate by `from_date`/`to_date`; Gregorian → stock parity).
- Contract `far.prepare_chart_data` and registry/diagnostics coverage.

### Fixed

- **Assets / Asset Value Analytics:** `KeyError: 'Apr 2026'` when Company Business
  Calendar is Jalali. Upstream FAR chart keyed Gregorian `formatdate(..., "MMM YYYY")`
  against Jalali `get_period_list` labels.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.31.0 |
| ERPNext | 16.32.0 |

No schema/data migration required from 1.9.0.

See [`docs/RELEASE_2_0_0.md`](docs/RELEASE_2_0_0.md).

## [1.9.0] — 2026-08-04

### Fixed

- **Gregorian Display Calendar:** Job Card (and other Datetime forms) no longer blank with
  `TypeError: this.sync_datepicker_state is not a function`.
  `JalaliControlDatetime` now delegates Frappe ≥16.29 `ControlDatetime`-only methods
  (`sync_datepicker_state` and related) that Gregorian mode invokes via upstream
  `.call(this)` into the captured prototype.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.29.0 |
| ERPNext | 16.30.0 |

Requires asset rebuild + cache clear after upgrade (`bench build --app persian_calendar`).

### Developer

- Invariant tests for `sync_datepicker_state` on `JalaliControlDatetime`.
- Cypress: `gregorian_job_card_datetime.js`.

See [`docs/RELEASE_NOTES_1.9.0.md`](docs/RELEASE_NOTES_1.9.0.md).

## [1.8.0] — 2026-07-30

Business Calendar Framework release candidate. Storage remains Gregorian; Display Calendar is presentation-only; Company Business Calendar drives period analytics via `BusinessPeriodEngine`.

### Added

- Company **Business Calendar** field and resolution (`Gregorian` / `Jalali`).
- **Calendar providers** + **CalendarEngine** (provider resolver only).
- **BusinessPeriodEngine** — canonical Monthly / Quarterly / Half-Yearly / Yearly period lists.
- **Financial Statements** `get_period_list` adapter + consumer identity rebind.
- **Budget** period generation via DocType override.
- **Monthly Distribution** periodwise / percentage adapters.
- **Trends** `get_period_date_ranges` + **Budget Variance** `execute` adapter.
- **Sales / Purchase Analytics** shared `Analytics` class adapters.
- **Stock Analytics** free-function adapters + manufacturing identity rebinds (Production Analytics, Work Order Summary, Job Card Summary).
- **CRM Sales Pipeline Analytics** Business Calendar allocation on `expected_closing`.
- **HRMS Vehicle Expenses** chart periods via Financial Statements `get_period_list` + Company filter (soft-skip without HRMS).
- Public **`toshamshi` / `toshamsi`** conversion API (Jinja + Python) with contracts.
- Upgrade safety: **contracts**, **registry**, **diagnostics**, **`release_check`**, public **SDK**.
- Desk Display Calendar coverage verified for CRM and HRMS (no domain-specific display adapters).
- Manual date-entry shorthand for Jalali desk inputs (from 1.7.0 line).

### Changed

- Centralized free-function patching through `apply_calendar_patches()` (idempotent lifecycle).
- Gregorian Company Business Calendar **delegates** to captured upstream callables.
- Labels never used as business keys; stable `BusinessPeriod.key` / scrubbed fieldnames.

### Improved

- Developer Guide recipes, Architecture Compatibility Matrix, Upgrade Guide.
- Manufacturing / Stock final audit (Phase 6B) — no speculative adapters.
- Soft-skip optional HRMS contract when the app is not installed.

### Fixed

- Sales Pipeline Jalali Month/Quarter buckets no longer follow Gregorian SQL `MONTH` / `QUARTER`.
- Vehicle Expenses chart can resolve Jalali periods when Company is selected.
- Financial / analytics consumers rebound after early imports.

### Developer

- `persian_calendar.api` surface for patches, resolution, and conversion.
- `docs/SDK.md`, `docs/API_REFERENCE.md`, adapter template (scaffold only).
- Contract catalog: 20 callables (1 optional: HRMS Vehicle Expenses).

### Framework

- Invariants: Storage = Gregorian; Display ≠ Business; single period engine; no `frappe.utils` monkey-patches.

### Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.28.0 |
| ERPNext | 16.29.0 |
| HRMS (optional) | 16.14.0 |
| Python | ≥ 3.10 (validated 3.14.2) |

### Upgrade Notes

1. Install / update app; run `bench migrate` if Company Business Calendar field is new on the site.
2. Set **Company → Business Calendar** (`Jalali` or `Gregorian`).
3. Clear cache / rebuild assets: `bench build --app persian_calendar` && `bench --site <site> clear-cache`.
4. Run `bench --site <site> execute persian_calendar.calendar.diagnostics.release_check` — expect **PASS**.
5. Re-audit patch targets after any ERPNext upgrade (see `docs/UPGRADE_GUIDE.md`).

See also: [`docs/RELEASE_NOTES_1.8.0.md`](docs/RELEASE_NOTES_1.8.0.md), [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md).

## [1.7.0] — 2026-07-14

### Added

- Manual Jalali date entry with shorthand formats in the desk datepicker.

### Changed

- Version bump to 1.7.0.

## [1.6.0] — prior

See git tags `v1.6.0` and earlier for historical desk Jalali support releases before the Business Calendar Framework.

[1.8.0]: https://github.com/sfarbod/persian_calendar_erpnext/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/sfarbod/persian_calendar_erpnext/compare/v1.6.0...v1.7.0
