"""Report SQL builders.

Every builder returns ``(sql, params)`` with parameterised filters only -
no user input is ever concatenated into the SQL string. Builders are pure
functions so they can be unit-tested without a live database; execution
against MySQL happens in :mod:`modules.report_engine`.
"""

from datetime import date, datetime
from typing import List, Optional, Tuple

SqlAndParams = Tuple[str, list]


def build_department_report(min_headcount: Optional[int] = None) -> SqlAndParams:
    """Headcount + salary aggregates per department.

    - LEFT JOIN keeps departments with zero employees visible
    - GROUP BY + COUNT/AVG/MIN/MAX/SUM aggregates
    - optional HAVING filters departments by minimum headcount
    - budget remaining computed as budget - total salaries
    """
    sql = (
        "SELECT d.dept_name, "
        "       d.location, "
        "       COUNT(e.emp_id)                                AS headcount, "
        "       ROUND(AVG(e.salary), 2)                          AS avg_salary, "
        "       MIN(e.salary)                                   AS min_salary, "
        "       MAX(e.salary)                                   AS max_salary, "
        "       COALESCE(SUM(e.salary), 0)                      AS total_salaries, "
        "       d.annual_budget - COALESCE(SUM(e.salary), 0)     AS budget_remaining "
        "FROM departments d "
        "LEFT JOIN employees e ON e.dept_id = d.dept_id "
        "GROUP BY d.dept_id, d.dept_name, d.location, d.annual_budget "
    )
    params: List = []
    if min_headcount is not None:
        sql += "HAVING COUNT(e.emp_id) >= %s "
        params.append(min_headcount)
    sql += "ORDER BY headcount DESC, d.dept_name"
    return sql, params


def build_employee_report(department: Optional[str] = None,
                          min_salary: Optional[float] = None,
                          since: Optional[str] = None,
                          limit: Optional[int] = None) -> SqlAndParams:
    """Individual employee roster with department (INNER JOIN) + filters."""
    sql = (
        "SELECT e.emp_id, "
        "       CONCAT(e.first_name, ' ', e.last_name) AS name, "
        "       d.dept_name, "
        "       e.email, "
        "       e.hire_date, "
        "       e.salary "
        "FROM employees e "
        "JOIN departments d ON d.dept_id = e.dept_id "
    )
    clauses: List[str] = []
    params: List = []
    if department:
        clauses.append("d.dept_name = %s")
        params.append(department)
    if min_salary is not None:
        clauses.append("e.salary >= %s")
        params.append(min_salary)
    if since:
        clauses.append("e.hire_date >= %s")
        params.append(_parse_date(since))
    if clauses:
        sql += "WHERE " + " AND ".join(clauses) + " "
    sql += "ORDER BY e.salary DESC"
    if limit is not None:
        sql += " LIMIT %s"
        params.append(limit)
    return sql, params


def build_company_summary() -> SqlAndParams:
    """Company-wide KPIs in one aggregate pass."""
    sql = (
        "SELECT COUNT(*)                    AS total_employees, "
        "       ROUND(AVG(salary), 2)       AS average_salary, "
        "       MIN(salary)                 AS lowest_salary, "
        "       MAX(salary)                 AS highest_salary, "
        "       ROUND(SUM(salary), 2)       AS total_payroll, "
        "       MIN(hire_date)              AS oldest_hire, "
        "       MAX(hire_date)              AS newest_hire "
        "FROM employees"
    )
    return sql, []


def build_top_department_by_headcount() -> SqlAndParams:
    """The single largest department (aggregate + filter via LIMIT 1)."""
    sql = (
        "SELECT d.dept_name, COUNT(e.emp_id) AS headcount "
        "FROM employees e "
        "JOIN departments d ON d.dept_id = e.dept_id "
        "GROUP BY d.dept_id, d.dept_name "
        "ORDER BY headcount DESC, d.dept_name "
        "LIMIT 1"
    )
    return sql, []


def build_raise_report() -> SqlAndParams:
    """Total raise per employee from salary_history.

    Uses a CTE + the LAG() window function to compare each salary change
    with the previous one, then SUMs the deltas per employee.
    """
    sql = (
        "WITH changes AS ( "
        "  SELECT emp_id, new_salary, "
        "         new_salary - LAG(new_salary) "
        "               OVER (PARTITION BY emp_id ORDER BY effective_date, hist_id) AS delta "
        "  FROM salary_history "
        ") "
        "SELECT e.emp_id, "
        "       CONCAT(e.first_name, ' ', e.last_name) AS name, "
        "       d.dept_name, "
        "       e.salary                                AS current_salary, "
        "       COALESCE(SUM(c.delta), 0)              AS total_raise "
        "FROM changes c "
        "JOIN employees e ON e.emp_id = c.emp_id "
        "JOIN departments d ON d.dept_id = e.dept_id "
        "GROUP BY e.emp_id, e.first_name, e.last_name, d.dept_name, e.salary "
        "ORDER BY total_raise DESC"
    )
    return sql, []


def build_performance_report(min_avg_rating: Optional[float] = None) -> SqlAndParams:
    """Average performance rating per department; HAVING filters weak groups."""
    sql = (
        "SELECT d.dept_name, "
        "       COUNT(r.review_id)        AS reviews, "
        "       ROUND(AVG(r.rating), 2)   AS avg_rating, "
        "       MAX(r.rating)             AS best_rating, "
        "       MIN(r.rating)             AS lowest_rating "
        "FROM performance_reviews r "
        "JOIN employees e ON e.emp_id = r.emp_id "
        "JOIN departments d ON d.dept_id = e.dept_id "
        "GROUP BY d.dept_id, d.dept_name "
    )
    params: List = []
    if min_avg_rating is not None:
        sql += "HAVING AVG(r.rating) >= %s "
        params.append(min_avg_rating)
    sql += "ORDER BY avg_rating DESC"
    return sql, params


# ---------------------------------------------------------------------------
# registry used by the CLI
# ---------------------------------------------------------------------------

REPORTS = {
    "departments": build_department_report,
    "employees": build_employee_report,
    "summary": build_company_summary,
    "top-department": build_top_department_by_headcount,
    "raises": build_raise_report,
    "performance": build_performance_report,
}


def _parse_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))
