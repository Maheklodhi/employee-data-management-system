"""Unit tests for the report SQL builders (no database needed)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules import reports


class DepartmentReportTests(unittest.TestCase):
    def test_base_query_uses_left_join_and_group_by(self):
        sql, params = reports.build_department_report()
        self.assertIn("LEFT JOIN employees", sql)
        self.assertIn("GROUP BY", sql)
        self.assertIn("COUNT(e.emp_id)", sql)
        self.assertIn("AVG(e.salary)", sql)
        self.assertIn("SUM(e.salary)", sql)
        self.assertEqual(params, [])

    def test_min_headcount_adds_having_clause(self):
        sql, params = reports.build_department_report(min_headcount=3)
        self.assertIn("HAVING COUNT(e.emp_id) >= %s", sql)
        self.assertEqual(params, [3])


class EmployeeReportTests(unittest.TestCase):
    def test_no_filters(self):
        sql, params = reports.build_employee_report()
        self.assertIn("JOIN departments d ON d.dept_id = e.dept_id", sql)
        self.assertNotIn("WHERE", sql)
        self.assertEqual(params, [])

    def test_all_filters_are_parameterised(self):
        sql, params = reports.build_employee_report(
            department="Sales", min_salary=50000, since="2022-01-01", limit=10
        )
        self.assertIn("WHERE d.dept_name = %s AND e.salary >= %s AND e.hire_date >= %s", sql)
        self.assertIn("LIMIT %s", sql)
        # No literal values leaked into the SQL text.
        self.assertNotIn("Sales", sql.replace("d.dept_name", ""))
        self.assertNotIn("50000", sql)
        self.assertNotIn("2022-01-01", sql)
        self.assertEqual(params[0], "Sales")
        self.assertEqual(params[3], 10)

    def test_limit_only(self):
        sql, params = reports.build_employee_report(limit=5)
        self.assertNotIn("WHERE", sql)
        self.assertEqual(params, [5])


class AggregateReportTests(unittest.TestCase):
    def test_company_summary_uses_aggregates(self):
        sql, _ = reports.build_company_summary()
        for fn in ("COUNT", "AVG", "MIN", "MAX", "SUM"):
            self.assertIn(fn, sql)

    def test_raise_report_uses_cte_and_window_function(self):
        sql, _ = reports.build_raise_report()
        self.assertIn("WITH changes AS", sql)
        self.assertIn("LAG(", sql)
        self.assertIn("PARTITION BY emp_id", sql)

    def test_performance_report_having(self):
        sql, params = reports.build_performance_report(min_avg_rating=3.5)
        self.assertIn("HAVING AVG(r.rating) >= %s", sql)
        self.assertEqual(params, [3.5])

    def test_registry_covers_all_builders(self):
        self.assertEqual(len(reports.REPORTS), 6)


if __name__ == "__main__":
    unittest.main()
