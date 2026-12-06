# Persian Calendar 2.1.5 — Report Compatibility (Query Builder & FS API)

## Summary

Restores Script/Query Report execution under **Jalali Business Calendar** after
ERPNext’s Trends Query Builder refactor and Financial Statements API changes
(validated on Frappe **16.63.1** / ERPNext **16.62.0**).

Primary reproduction: **Purchase Order Trends** raised

`MySQLdb.OperationalError: (1054, "Unknown column 'tabPurchase Order.S' in 'SELECT'")`.

## Root causes

### 1. Trends `period_wise_columns_query` (Persian Calendar)

ERPNext ≥16.60 builds Trends via Query Builder and does:

```python
base.select(*conditions["based_on_select"], *conditions["period_wise_select"])
```

Persian Calendar’s Jalali adapter still returned a **raw SQL string**
(`"SUM(IF(...)), ..."`). Star-unpacking that string selected single characters
as columns — first `S` from `SUM` → `tabPurchase Order.S`.

Gregorian Business Calendar was unaffected (delegated to stock ERPNext).

### 2. Financial Statements `get_period_list` signature (Persian Calendar)

ERPNext 16.62 added keyword `split_on_fiscal_year` to `get_period_list`.
The Jalali/Gregorian adapter did not accept it, so Balance Sheet / Profit and
Loss failed with `TypeError: unexpected keyword argument 'split_on_fiscal_year'`
when calendar patches were active.

## Fix

- Rewrite Jalali `_jalali_period_wise_columns_query` to return a **list of QB
  terms** (`Sum(Case.when(...))`) using stock `get_period_wise_terms` /
  `get_trans_date` / `get_tables`, while keeping Jalali period ranges and labels.
- Extend FS `get_period_list` adapter with `split_on_fiscal_year` (+ `**kwargs`
  filtered against the captured original signature) and mirror FY clamp behavior
  on the Jalali path.

## Upgrade

```bash
bench build --app persian_calendar
bench --site <site> clear-cache
```

No migrate required for this release. Hard-refresh Desk after build.

## Compatibility

| Component | Validated |
|-----------|-----------|
| Frappe | 16.63.1 |
| ERPNext | 16.62.0 |

## Known environment limitations

- Full Desk HTTP boot on this site may still be blocked by
  **erpnext_extensions** upgrade guards (RIV / GL / UVR allow-lists) that do not
  yet include ERPNext 16.62 / Frappe 16.63. Report execution was verified via
  `bench console` / `query_report.run` with calendar patches applied.
- `bench migrate` can fail in `post_schema_updates` for the same
  erpnext_extensions guard. That is outside Persian Calendar.

## Regression coverage

- Trends unit suite (`calendar.integrations.test_trends`)
- `jalali_support.test_trends_report_qb` (PO Trends execute + QB contract)
- List View filter suite from v2.1.4 (no regression)

## Related site findings (not PC code changes)

- Custom Query Report `test1` (erpnext_extensions module) called undocumented MariaDB UDF `jalali_date`. Fixed in erpnext_extensions 5.8.13 via query rewrite to Gregorian datetimes — no UDF installed.
- Custom Script Report `My Assets` calls `toshamshi(...)` in Script Report sandbox; `toshamshi` is a Print/Jinja helper only. Remains BLOCKED as custom misuse — not a PC adapter regression.
- Job Card component-return bypass in erpnext_extensions stays fail-closed on ERPNext 16.62 (semantic Core change).
