-- =============================================================
-- Employee Data Management System - relational schema
-- Idempotent: safe to run repeatedly.
-- =============================================================

CREATE DATABASE IF NOT EXISTS employee_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE employee_db;

-- -------------------------------------------------------------
-- Departments (parent of the 1:N relationship to employees)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS departments (
    dept_id       INT AUTO_INCREMENT PRIMARY KEY,
    dept_name     VARCHAR(60)  NOT NULL UNIQUE,
    location      VARCHAR(100) NOT NULL,
    annual_budget DECIMAL(12, 2) NOT NULL DEFAULT 0 CHECK (annual_budget >= 0)
);

-- -------------------------------------------------------------
-- Employees (child table; dept_id is a RESTRICT FK so a
-- department cannot be removed while people are still in it)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS employees (
    emp_id     INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50)  NOT NULL,
    last_name  VARCHAR(50)  NOT NULL,
    email      VARCHAR(120) NOT NULL UNIQUE,
    phone      VARCHAR(30)  NULL,
    hire_date  DATE         NOT NULL,
    salary     DECIMAL(10, 2) NOT NULL CHECK (salary >= 0),
    dept_id    INT NOT NULL,
    CONSTRAINT fk_emp_dept
        FOREIGN KEY (dept_id) REFERENCES departments (dept_id)
        ON DELETE RESTRICT,
    KEY idx_emp_dept (dept_id),
    KEY idx_emp_hire (hire_date)
);

-- -------------------------------------------------------------
-- Salary history (1:N per employee; CASCADE on employee delete)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS salary_history (
    hist_id      INT AUTO_INCREMENT PRIMARY KEY,
    emp_id       INT NOT NULL,
    effective_date DATE NOT NULL,
    new_salary   DECIMAL(10, 2) NOT NULL CHECK (new_salary >= 0),
    reason       VARCHAR(80) NULL,
    CONSTRAINT fk_hist_emp
        FOREIGN KEY (emp_id) REFERENCES employees (emp_id)
        ON DELETE CASCADE,
    KEY idx_hist_emp (emp_id)
);

-- -------------------------------------------------------------
-- Performance reviews (one per employee per year)
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS performance_reviews (
    review_id   INT AUTO_INCREMENT PRIMARY KEY,
    emp_id      INT NOT NULL,
    review_year YEAR NOT NULL,
    rating      DECIMAL(2, 1) NOT NULL CHECK (rating BETWEEN 1.0 AND 5.0),
    notes       VARCHAR(255) NULL,
    UNIQUE KEY uq_review (emp_id, review_year),
    CONSTRAINT fk_rev_emp
        FOREIGN KEY (emp_id) REFERENCES employees (emp_id)
        ON DELETE CASCADE,
    KEY idx_rev_year (review_year)
);
