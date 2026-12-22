"""CRUD operations for departments and employees (parameterised SQL only)."""

import logging
from datetime import date, datetime
from typing import Dict, List, Optional

import mysql.connector

from database.connection import get_connection

logger = logging.getLogger(__name__)


class DataError(Exception):
    """User-facing data problem (unknown dept, duplicate email, blocked delete)."""


# ---------------------------------------------------------------------------
# Departments
# ---------------------------------------------------------------------------

def add_department(name: str, location: str, budget: float = 0.0) -> int:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO departments (dept_name, location, annual_budget) "
                "VALUES (%s, %s, %s)",
                (name, location, budget),
            )
            new_id = cur.lastrowid
        conn.commit()
        logger.info("Added department %r (id=%s).", name, new_id)
        return new_id
    except mysql.connector.IntegrityError as exc:
        conn.rollback()
        raise DataError(f"Department '{name}' already exists.") from exc
    finally:
        conn.close()


def delete_department(dept_id: int) -> None:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM employees WHERE dept_id = %s", (dept_id,))
            in_use = cur.fetchone()[0]
            if in_use:
                raise DataError(
                    f"Department {dept_id} still has {in_use} employee(s); "
                    f"reassign or remove them first (FK RESTRICT)."
                )
            cur.execute("DELETE FROM departments WHERE dept_id = %s", (dept_id,))
            if cur.rowcount == 0:
                raise DataError(f"Department {dept_id} does not exist.")
        conn.commit()
        logger.info("Deleted department %s.", dept_id)
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def _dept_id_by_name(conn, dept_name: str) -> int:
    with conn.cursor() as cur:
        cur.execute("SELECT dept_id FROM departments WHERE dept_name = %s", (dept_name,))
        row = cur.fetchone()
    if row is None:
        raise DataError(f"Unknown department '{dept_name}'. Use add-department first.")
    return row[0]


def _parse_date(value) -> date:
    """Accept date, datetime or 'YYYY-MM-DD' strings."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


# ---------------------------------------------------------------------------
# Employees
# ---------------------------------------------------------------------------

def add_employee(first: str, last: str, email: str, department: str,
                 salary: float, hire_date, phone: Optional[str] = None) -> int:
    parsed_date = _parse_date(hire_date)
    conn = get_connection()
    try:
        dept_id = _dept_id_by_name(conn, department)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO employees "
                "(first_name, last_name, email, phone, hire_date, salary, dept_id) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (first, last, email, phone, parsed_date, salary, dept_id),
            )
            new_id = cur.lastrowid
            # Journal the starting salary too.
            cur.execute(
                "INSERT INTO salary_history (emp_id, effective_date, new_salary, reason) "
                "VALUES (%s, %s, %s, 'Initial offer')",
                (new_id, parsed_date, salary),
            )
        conn.commit()
        logger.info("Added employee %s %s (id=%s, dept=%s).",
                    first, last, new_id, department)
        return new_id
    except mysql.connector.IntegrityError as exc:
        conn.rollback()
        raise DataError(f"Email '{email}' is already in use.") from exc
    finally:
        conn.close()


def update_employee(emp_id: int, salary: Optional[float] = None,
                    email: Optional[str] = None, phone: Optional[str] = None,
                    department: Optional[str] = None,
                    hire_date: Optional[str] = None) -> None:
    conn = get_connection()
    try:
        sets: List[str] = []
        params: list = []
        if salary is not None:
            sets.append("salary = %s"); params.append(salary)
        if email is not None:
            sets.append("email = %s"); params.append(email)
        if phone is not None:
            sets.append("phone = %s"); params.append(phone)
        if department is not None:
            sets.append("dept_id = %s"); params.append(_dept_id_by_name(conn, department))
        if hire_date is not None:
            sets.append("hire_date = %s"); params.append(_parse_date(hire_date))

        if not sets:
            raise DataError("Nothing to update - pass at least one field.")

        params.append(emp_id)
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE employees SET {', '.join(sets)} WHERE emp_id = %s", params
            )
            if cur.rowcount == 0:
                conn.rollback()
                raise DataError(f"Employee {emp_id} does not exist.")
            if salary is not None:
                cur.execute(
                    "INSERT INTO salary_history (emp_id, effective_date, new_salary, reason) "
                    "VALUES (%s, CURDATE(), %s, 'Manual update')",
                    (emp_id, salary),
                )
        conn.commit()
        logger.info("Updated employee %s.", emp_id)
    except DataError:
        conn.rollback()
        raise
    finally:
        conn.close()


def delete_employee(emp_id: int) -> None:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM employees WHERE emp_id = %s", (emp_id,))
            if cur.rowcount == 0:
                raise DataError(f"Employee {emp_id} does not exist.")
        conn.commit()
        logger.info("Deleted employee %s (history + reviews cascaded).", emp_id)
    except DataError:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_employees(department: Optional[str] = None,
                   min_salary: Optional[float] = None,
                   since: Optional[str] = None) -> List[Dict]:
    """Filtered employee roster with department name (JOIN + WHERE)."""
    where = " WHERE 1 = 1"
    params: list = []
    if department:
        where += " AND d.dept_name = %s"
        params.append(department)
    if min_salary is not None:
        where += " AND e.salary >= %s"
        params.append(min_salary)
    if since:
        where += " AND e.hire_date >= %s"
        params.append(_parse_date(since))

    sql = (
        "SELECT e.emp_id, e.first_name, e.last_name, e.email, e.hire_date, "
        "e.salary, d.dept_name "
        "FROM employees e "
        "JOIN departments d ON d.dept_id = e.dept_id"
        + where +
        " ORDER BY d.dept_name, e.last_name, e.first_name"
    )
    conn = get_connection()
    try:
        with conn.cursor(dictionary=True) as cur:
            cur.execute(sql, params)
            return list(cur.fetchall())
    finally:
        conn.close()

