"""Employee Data Management System - CLI entry point.

Subcommands:
    setup              create database, tables and demo data
    add-department     add a department
    add-employee       add an employee (auto-journals the starting salary)
    update-employee    change salary/email/phone/dept/hire_date (+ journals raises)
    delete-employee    remove an employee (history & reviews cascade)
    delete-department  remove an empty department (RESTRICT-protected)
    list-employees     filtered roster
    report <name>      departments | employees | summary | top-department |
                       raises | performance   (JOIN + filter + aggregate SQL)
"""

import argparse
import logging
import sys

from config.settings import LOG_LEVEL
from database.connection import setup_database
from modules import crud, display, report_engine
from modules.crud import DataError
from modules.report_engine import ReportError


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="edms", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("setup", help="create schema + seed demo data")

    d = sub.add_parser("add-department", help="add a department")
    d.add_argument("--name", required=True)
    d.add_argument("--location", required=True)
    d.add_argument("--budget", type=float, default=0.0)

    e = sub.add_parser("add-employee", help="add an employee")
    e.add_argument("--first", required=True)
    e.add_argument("--last", required=True)
    e.add_argument("--email", required=True)
    e.add_argument("--department", required=True)
    e.add_argument("--salary", type=float, required=True)
    e.add_argument("--hire-date", required=True, help="YYYY-MM-DD")
    e.add_argument("--phone", default=None)

    u = sub.add_parser("update-employee", help="update one employee")
    u.add_argument("emp_id", type=int)
    u.add_argument("--salary", type=float)
    u.add_argument("--email")
    u.add_argument("--phone")
    u.add_argument("--department")
    u.add_argument("--hire-date", help="YYYY-MM-DD")

    de = sub.add_parser("delete-employee", help="delete one employee")
    de.add_argument("emp_id", type=int)

    dd = sub.add_parser("delete-department", help="delete an empty department")
    dd.add_argument("dept_id", type=int)

    ls = sub.add_parser("list-employees", help="filtered employee roster")
    ls.add_argument("--department")
    ls.add_argument("--min-salary", type=float)
    ls.add_argument("--since", help="hired on/after YYYY-MM-DD")

    r = sub.add_parser("report", help="run a report")
    r.add_argument("name", choices=report_engine.list_reports())
    r.add_argument("--min-headcount", type=int, default=None,
                   help="departments report: keep only depts with >= N staff")
    r.add_argument("--department", help="employees report")
    r.add_argument("--min-salary", type=float, default=None,
                   help="employees report")
    r.add_argument("--since", help="employees report: hired on/after YYYY-MM-DD")
    r.add_argument("--limit", type=int, default=None, help="employees report")
    r.add_argument("--min-avg-rating", type=float, default=None,
                   help="performance report")
    return p


def cmd_report(args) -> int:
    kwargs = {}
    if args.name == "departments" and args.min_headcount is not None:
        kwargs["min_headcount"] = args.min_headcount
    if args.name == "employees":
        if args.department:
            kwargs["department"] = args.department
        if args.min_salary is not None:
            kwargs["min_salary"] = args.min_salary
        if args.since:
            kwargs["since"] = args.since
        if args.limit is not None:
            kwargs["limit"] = args.limit
    if args.name == "performance" and args.min_avg_rating is not None:
        kwargs["min_avg_rating"] = args.min_avg_rating

    data = report_engine.run_report(args.name, **kwargs)
    display.print_report(args.name.upper(), data["columns"], data["rows"])
    return 0


def main(argv=None) -> int:
    logging.basicConfig(level=LOG_LEVEL, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)

    try:
        if args.command == "setup":
            setup_database()
            print("Database ready (schema + demo data).")
            return 0
        if args.command == "add-department":
            new_id = crud.add_department(args.name, args.location, args.budget)
            print(f"Department added with id {new_id}.")
            return 0
        if args.command == "add-employee":
            new_id = crud.add_employee(
                args.first, args.last, args.email, args.department,
                args.salary, args.hire_date, args.phone,
            )
            print(f"Employee added with id {new_id}.")
            return 0
        if args.command == "update-employee":
            crud.update_employee(
                args.emp_id, salary=args.salary, email=args.email,
                phone=args.phone, department=args.department,
                hire_date=args.hire_date,
            )
            print(f"Employee {args.emp_id} updated.")
            return 0
        if args.command == "delete-employee":
            crud.delete_employee(args.emp_id)
            print(f"Employee {args.emp_id} deleted.")
            return 0
        if args.command == "delete-department":
            crud.delete_department(args.dept_id)
            print(f"Department {args.dept_id} deleted.")
            return 0
        if args.command == "list-employees":
            rows = crud.list_employees(args.department, args.min_salary, args.since)
            cols = ["emp_id", "first_name", "last_name", "email",
                    "hire_date", "salary", "dept_name"]
            display.print_report(
                "EMPLOYEE ROSTER", cols, [[r[c] for c in cols] for r in rows]
            )
            return 0
        if args.command == "report":
            return cmd_report(args)
    except DataError as exc:
        print(f"Data error: {exc}")
        return 2
    except ReportError as exc:
        print(f"Report error: {exc}")
        return 2
    except Exception as exc:
        logging.getLogger(__name__).exception("Command failed")
        print(f"Failed: {exc}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
