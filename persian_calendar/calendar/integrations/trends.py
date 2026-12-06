"""Trends adapters — Business Calendar-aware period ranges and column labels.

Stock surfaces (ERPNext v16)::

    get_period_date_ranges(period, fiscal_year=None, year_start_date=None)
        → list[[start_date, end_date], ...]

    period_wise_columns_query(filters, trans)
        → (period_columns, period_select_terms)

``get_period_date_ranges`` has no company argument on stock. Resolution order:

1. Explicit ``company`` keyword (adapter extension; stock callers omit it)
2. Fiscal Year company links (all must share one Business Calendar)
3. CalendarEngine company fallback (user default / Global Defaults)
4. Gregorian safe default

Gregorian Business Calendar → captured real ERPNext functions.
Jalali → BusinessPeriodEngine ranges (Gregorian storage dates) + Jalali column labels.

ERPNext ≥16.60 builds Trends via Query Builder. The Jalali adapter must return
a **list of QB terms** (``Sum(Case.when(...))``), not a raw SQL string. Star-
unpacking a SQL string into ``select(*)`` produced ``Unknown column
'tabPurchase Order.S'`` (first character of ``SUM(...)``).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import frappe
from frappe import _
from frappe.query_builder.functions import Sum
from frappe.utils import getdate

from persian_calendar.calendar.adapter_helpers import (
	company_from_filters,
	report_locale,
	resolve_business_calendar,
)
from persian_calendar.calendar.engine import CalendarEngine
from persian_calendar.calendar.period_engine import BusinessPeriodEngine
from persian_calendar.calendar.period_labels import format_trends_column_label
from persian_calendar.calendar.resolve import (
	BUSINESS_CALENDAR_GREGORIAN,
	BUSINESS_CALENDAR_JALALI,
	get_business_calendar_for_company,
)

_original_get_period_date_ranges: Callable[..., Any] | None = None
_original_period_wise_columns_query: Callable[..., Any] | None = None


def set_original_get_period_date_ranges(fn: Callable[..., Any]) -> None:
	global _original_get_period_date_ranges
	if _original_get_period_date_ranges is None:
		_original_get_period_date_ranges = fn


def get_original_get_period_date_ranges() -> Callable[..., Any] | None:
	return _original_get_period_date_ranges


def set_original_period_wise_columns_query(fn: Callable[..., Any]) -> None:
	global _original_period_wise_columns_query
	if _original_period_wise_columns_query is None:
		_original_period_wise_columns_query = fn


def get_original_period_wise_columns_query() -> Callable[..., Any] | None:
	return _original_period_wise_columns_query


def get_period_date_ranges(period, fiscal_year=None, year_start_date=None, company=None):
	"""Drop-in replacement for ``erpnext.controllers.trends.get_period_date_ranges``."""
	company = company or _resolve_company(fiscal_year)
	bc = get_business_calendar_for_company(company) if company else BUSINESS_CALENDAR_GREGORIAN

	if bc == BUSINESS_CALENDAR_GREGORIAN:
		if _original_get_period_date_ranges is None:
			frappe.throw(
				_(
					"Trends period adapter is active but the original "
					"get_period_date_ranges was not captured. Call apply_calendar_patches()."
				)
			)
		return _original_get_period_date_ranges(period, fiscal_year, year_start_date)

	return _jalali_period_date_ranges(period, fiscal_year, year_start_date)


def period_wise_columns_query(filters, trans):
	"""Drop-in for ``erpnext.controllers.trends.period_wise_columns_query``.

	Jalali Business Calendar:
	- Passes ``company`` into ``get_period_date_ranges`` (stable multi-company)
	- Labels periods with Jalali month/quarter names (not Gregorian ``%b``)
	- Returns Query Builder select terms (ERPNext ≥16.60 contract)
	- Allocation still uses inclusive ``BETWEEN`` on Gregorian storage dates

	Gregorian Business Calendar → captured stock implementation unchanged.
	"""
	company = company_from_filters(filters)
	bc = resolve_business_calendar(company, get_bc=get_business_calendar_for_company)

	if bc != BUSINESS_CALENDAR_JALALI:
		if _original_period_wise_columns_query is None:
			frappe.throw(
				_(
					"Trends columns adapter is active but the original "
					"period_wise_columns_query was not captured. Call apply_calendar_patches()."
				)
			)
		return _original_period_wise_columns_query(filters, trans)

	return _jalali_period_wise_columns_query(filters, trans)


def _jalali_period_wise_columns_query(filters, trans):
	"""Mirror stock Trends QB construction with Jalali labels + company-aware ranges.

	Must return ``(columns: list[str], period_select: list[Criterion])`` — the same
	shape as ``erpnext.controllers.trends.period_wise_columns_query`` after the
	Query Builder refactor. Returning a raw SQL string breaks ``select(*terms)``.
	"""
	# Import stock helpers from the live module (patched get_period_date_ranges is ours).
	from erpnext.controllers.trends import get_period_wise_terms, get_tables, get_trans_date

	# Stock get_trans_date uses attribute access (filters.period_based_on).
	filters = frappe._dict(filters or {})

	pwc: list[str] = []
	period_select: list[Any] = []
	company = company_from_filters(filters)
	period = filters.get("period")
	bet_dates = get_period_date_ranges(period, filters.get("fiscal_year"), company=company)

	t1, t2 = get_tables(trans)
	trans_date = get_trans_date(filters, trans, t1)

	if period != "Yearly":
		locale = report_locale()
		for dt in bet_dates:
			_append_jalali_period_columns(dt, period, pwc, locale=locale)
			period_select += get_period_wise_terms(dt, trans_date, t2)
	else:
		fy = filters.get("fiscal_year")
		pwc = [
			_(fy) + " (" + _("Qty") + "):Float:120",
			_(fy) + " (" + _("Amt") + "):Currency/currency:120",
		]
		period_select = [Sum(t2.stock_qty), Sum(t2.base_net_amount)]

	# Trailing Total(Qty)/Total(Amt) pair — same as stock
	period_select += [Sum(t2.stock_qty), Sum(t2.base_net_amount)]
	return pwc, period_select


def _append_jalali_period_columns(bet_dates, period, pwc, *, locale: str) -> None:
	sd = getdate(bet_dates[0])
	ed = getdate(bet_dates[1])
	label = format_trends_column_label(sd, ed, period, locale=locale)
	pwc += [
		_(label) + " (" + _("Qty") + "):Float:120",
		_(label) + " (" + _("Amt") + "):Currency/currency:120",
	]


def _period_select_sql_preview(period_select: list[Any]) -> str:
	"""Test helper: flatten QB terms to SQL text for bound assertions."""
	parts = []
	for term in period_select:
		if hasattr(term, "get_sql"):
			try:
				parts.append(term.get_sql())
				continue
			except Exception:
				pass
		parts.append(str(term))
	return " ".join(parts)


def _jalali_period_date_ranges(period, fiscal_year, year_start_date):
	year_start, year_end = _fiscal_bounds(fiscal_year, year_start_date)
	cal = CalendarEngine.jalali()
	bp_list = BusinessPeriodEngine.generate(
		start_date=year_start,
		end_date=year_end,
		periodicity=period,
		provider=cal,
	)
	# Stock return shape: list of [start, end] (mutable lists)
	return [[bp.from_date, bp.to_date] for bp in bp_list]


def _fiscal_bounds(fiscal_year, year_start_date):
	if year_start_date and fiscal_year:
		year_start_date = getdate(year_start_date)
		year_end_date = getdate(frappe.get_cached_value("Fiscal Year", fiscal_year, "year_end_date"))
		return year_start_date, year_end_date

	if year_start_date and not fiscal_year:
		# Stock path leaves year_end unbound — mirror by requiring FY when possible.
		# If only start is given, treat as single-day fallback (should not happen in BVR).
		start = getdate(year_start_date)
		return start, start

	year_start_date, year_end_date = frappe.get_cached_value(
		"Fiscal Year", fiscal_year, ["year_start_date", "year_end_date"]
	)
	return getdate(year_start_date), getdate(year_end_date)


def _resolve_company(fiscal_year: str | None) -> str | None:
	"""Resolve company for Business Calendar without using Display Calendar."""
	# 1. Report / form filters when present
	try:
		form = getattr(frappe.local, "form_dict", None) or {}
		company = form.get("company")
		if company:
			return company
	except Exception:
		pass

	# 2. Fiscal Year company links — reject mixed calendars
	if fiscal_year:
		companies = frappe.get_all(
			"Fiscal Year Company",
			filters={"parent": fiscal_year},
			pluck="company",
		)
		if companies:
			unique = {get_business_calendar_for_company(c) for c in companies}
			if len(unique) > 1:
				frappe.throw(
					_(
						"Fiscal Year {0} is linked to companies with different Business "
						"Calendars ({1}). Trends/Budget Variance require a single Business "
						"Calendar. Select one company or align Company.business_calendar."
					).format(fiscal_year, ", ".join(sorted(unique)))
				)
			return companies[0]

	# 3. CalendarEngine / resolver fallback (user default company → Global Defaults)
	try:
		from frappe.defaults import get_user_default

		company = get_user_default("company")
		if company:
			return company
	except Exception:
		pass

	try:
		return frappe.db.get_single_value("Global Defaults", "default_company")
	except Exception:
		return None
