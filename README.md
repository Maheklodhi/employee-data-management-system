# Employee Data Management System (MySQL)

A Python + MySQL system that stores employee and department data in a
**normalized relational schema** and produces management reports using
**JOINs, parameterised filters and aggregate functions**
(`COUNT / AVG / MIN / MAX / SUM`, `GROUP BY / HAVING`, CTEs + window functions).

## Relational design

```
departments (dept_id PK, dept_name UNIQUE, location, annual_budget)
     │ 1:N (RESTRICT - protected while employees exist)
employees (emp_id PK, first/last, email UNIQUE, phone, hire_date,
           salary, dept_id FK)
     │ 1:N CASCADE
salary_history (hist_id PK, emp_id FK, effective_date, new_salary, reason)
     │ 1:N CASCADE
performance_reviews (review_id PK, emp_id FK, review_year, rating, notes,
           UNIQUE(emp_id, review_year))
```

- `ON DELETE RESTRICT` on `employees.dept_id` → you cannot delete a
  department that still employs people (data safety).
- `ON DELETE CASCADE` on child tables → removing an employee also removes
  their salary history and reviews.
- `CHECK (salary >= 0)`, `CHECK (rating BETWEEN 1 AND 5)` keep values sane.

## Project structure

```
employee-data-management-system/
├── main.py                  # CLI entry point (all commands below)
├── requirements.txt         # mysql-connector-python
├── config/
│   ├── __init__.py
│   └── settings.py          # DB config (env-overridable)
├── database/
│   ├── __init__.py
│   ├── connection.py        # get_connection, load_schema, load_seed_data
│   ├── schema.sql           # relational DDL (idempotent)
│   └── seed.sql             # demo data (5 depts, 10 employees, ...)
├── modules/
│   ├── __init__.py
│   ├── crud.py              # add / update / delete / list operations
│   ├── reports.py           # report builders (pure SQL fragments, testable)
│   ├── report_engine.py     # executes report builders against MySQL
│   └── display.py           # ASCII table formatter
└── tests/
    ├── test_reports.py      # JOIN / HAVING / filter clause assertions
    └── test_display.py      # table formatting tests
```

## Setup (one time)

```powershell
pip install -r requirements.txt
python main.py setup          # creates employee_db + tables + demo data
```

## Commands

```powershell
# --- data management (CRUD) ---
python main.py add-department --name "Legal" --location "Berlin" --budget 250000
python main.py add-employee --first "Jane" --last "Doe" --email jane@corp.com ^
     --department Sales --job-title "Sales Rep" --salary 48000 --hire-date 2026-01-05
python main.py update-employee 3 --salary 71000
python main.py delete-employee 3
python main.py delete-department 9
python main.py list-employees --department Engineering --min-salary 50000 --since 2022-01-01

# --- reports (JOINs + filters + aggregates) ---
python main.py report departments                 # headcount, avg/min/max/sum salary, budget left
python main.py report departments --min-headcount 3
python main.py report employees --department Sales --min-salary 50000 --limit 10
python main.py report summary                     # company-wide KPIs
python main.py report raises                      # total raises per employee (CTE + LAG window fn)
python main.py report performance --min-avg-rating 3.5
```

Exit codes: `0` ok, `2` database/usage error. Reports print an aligned
ASCII table to the console.
