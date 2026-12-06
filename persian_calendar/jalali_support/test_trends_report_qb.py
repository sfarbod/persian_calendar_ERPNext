# Copyright (c) 2026, Persian Calendar and contributors
# For license information, please see license.txt

"""v2.1.5 regression: Trends reports under Jalali Business Calendar use QB terms."""

from __future__ import annotations

import frappe
from frappe.tests.utils import FrappeTestCase

from persian_calendar.calendar.patches import apply_calendar_patches, reset_calendar_patches_for_tests


class TestTrendsReportQueryBuilderCompat(FrappeTestCase):
	def setUp(self):
		reset_calendar_patches_for_tests()
		apply_calendar_patches()

	def tearDown(self):
		reset_calendar_patches_for_tests()

	def _filters(self):
		company = frappe.db.get_single_value("Global Defaults", "default_company") or frappe.db.get_value(
			"Company", {}, "name"
		)
		fy = frappe.db.get_value("Fiscal Year", {"name": "1405"}, "name") or frappe.db.get_value(
			"Fiscal Year", {}, "name"
		)
		self.assertTrue(company)
		self.assertTrue(fy)
		return frappe._dict(
			{
				"company": company,
				"period": "Monthly",
				"fiscal_year": fy,
				"based_on": "Item",
				"item_code": [],
			}
		)

	def test_period_wise_columns_returns_qb_list_under_jalali(self):
		from persian_calendar.calendar.integrations import trends as trends_adapter
		from persian_calendar.calendar.resolve import get_business_calendar_for_company

		filters = self._filters()
		bc = get_business_calendar_for_company(filters.company)
		if bc != "Jalali":
			self.skipTest(f"Company {filters.company} Business Calendar is {bc}, need Jalali")

		_pwc, period_select = trends_adapter.period_wise_columns_query(filters, "Purchase Order")
		self.assertIsInstance(period_select, list)
		self.assertFalse(isinstance(period_select, str))
		self.assertGreater(len(period_select), 2)
		for term in period_select:
			self.assertNotIsInstance(term, str)

	def test_purchase_order_trends_executes_with_jalali_patches(self):
		from erpnext.buying.report.purchase_order_trends.purchase_order_trends import execute
		from persian_calendar.calendar.resolve import get_business_calendar_for_company

		filters = self._filters()
		bc = get_business_calendar_for_company(filters.company)
		if bc != "Jalali":
			self.skipTest(f"Company {filters.company} Business Calendar is {bc}, need Jalali")

		columns, data, _message, _chart = execute(filters)
		self.assertTrue(columns)
		self.assertIsInstance(data, list)
		# Non-empty fixture site should return rows; empty still must not raise SQL errors.
		self.assertGreaterEqual(len(data), 1)

	def test_query_report_run_purchase_order_trends(self):
		from frappe.desk.query_report import run
		from persian_calendar.calendar.resolve import get_business_calendar_for_company

		filters = self._filters()
		bc = get_business_calendar_for_company(filters.company)
		if bc != "Jalali":
			self.skipTest(f"Company {filters.company} Business Calendar is {bc}, need Jalali")

		result = run("Purchase Order Trends", filters=filters, ignore_prepared_report=True)
		self.assertIn("result", result)
		self.assertIn("columns", result)
		self.assertGreaterEqual(len(result["result"]), 1)

	def test_star_unpack_string_would_fail_but_adapter_does_not(self):
		"""Document the failure mode: select(*'SUM...') → column S."""
		from frappe.query_builder import DocType

		t1 = DocType("Purchase Order")
		sql = frappe.qb.from_(t1).select(*"Status").limit(1).get_sql()
		self.assertIn("`S`", sql)
		self.assertIn("`t`", sql)
