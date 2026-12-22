-- Demo data for the Employee Data Management System.
-- Applied only when the employees table is empty (see connection.py).

INSERT INTO departments (dept_name, location, annual_budget) VALUES
    ('Engineering', 'Berlin',     900000.00),
    ('Sales',       'New York',   700000.00),
    ('Marketing',   'London',     400000.00),
    ('Finance',     'Frankfurt',  300000.00),
    ('HR',          'Berlin',     200000.00);

INSERT INTO employees (first_name, last_name, email, phone, hire_date, salary, dept_id) VALUES
    ('Ulf',     'Hoffmann', 'ulf.hoffmann@corp.com',    '+49 30 1111', '2015-03-01', 92000.00, 1),
    ('Nadia',   'Khan',     'nadia.khan@corp.com',      '+44 20 2222', '2017-06-15', 88000.00, 1),
    ('Pavel',   'Novak',    'pavel.novak@corp.com',     '+420 601 333', '2019-01-10', 81000.00, 1),
    ('Ilya',    'Petrov',   'ilya.petrov@corp.com',     '+48 22 4444', '2021-09-01', 76000.00, 1),
    ('Grace',   'Okafor',   'grace.okafor@corp.com',    '+1 212 5551', '2016-02-20', 64000.00, 2),
    ('Marco',   'Rossi',    'marco.rossi@corp.com',     '+39 06 6666', '2018-11-05', 58000.00, 2),
    ('Lena',    'Fischer',  'lena.fischer@corp.com',    '+49 89 7777', '2020-04-01', 52000.00, 2),
    ('Sofia',   'Marinova', 'sofia.marinova@corp.com',  '+359 2 8888', '2022-07-18', 47000.00, 3),
    ('Jonas',   'Weber',    'jonas.weber@corp.com',     '+49 69 9999', '2014-10-01', 71000.00, 4),
    ('Amira',   'Haddad',   'amira.haddad@corp.com',    '+212 5 1212', '2019-05-13', 65000.00, 5);

INSERT INTO salary_history (emp_id, effective_date, new_salary, reason) VALUES
    (1, '2015-03-01', 75000.00, 'Initial offer'),
    (1, '2018-03-01', 85000.00, 'Annual raise'),
    (1, '2021-03-01', 92000.00, 'Promotion - Team Lead'),
    (2, '2017-06-15', 70000.00, 'Initial offer'),
    (2, '2020-06-15', 88000.00, 'Market adjustment'),
    (3, '2019-01-10', 70000.00, 'Initial offer'),
    (3, '2022-01-10', 81000.00, 'Annual raise'),
    (5, '2016-02-20', 55000.00, 'Initial offer'),
    (5, '2019-02-20', 61000.00, 'Annual raise'),
    (5, '2022-02-20', 64000.00, 'Annual raise'),
    (7, '2020-04-01', 45000.00, 'Initial offer'),
    (7, '2023-04-01', 52000.00, 'Performance raise'),
    (9, '2014-10-01', 60000.00, 'Initial offer'),
    (9, '2017-10-01', 66000.00, 'Annual raise'),
    (9, '2020-10-01', 71000.00, 'Annual raise');

INSERT INTO performance_reviews (emp_id, review_year, rating, notes) VALUES
    (1, 2022, 4.5, 'Strong technical leadership'),
    (1, 2023, 4.8, 'Exceeds expectations'),
    (2, 2022, 4.0, 'Consistent delivery'),
    (2, 2023, 4.2, 'Good mentor behaviour'),
    (3, 2022, 3.5, 'Solid, room to grow'),
    (3, 2023, 3.9, 'Improving steadily'),
    (4, 2022, 3.2, 'Meets baseline'),
    (5, 2022, 4.6, 'Top of her cohort'),
    (5, 2023, 4.9, 'Outstanding year'),
    (6, 2022, 3.8, 'Good quota attainment'),
    (6, 2023, 4.1, 'Exceeded quota Q4'),
    (7, 2022, 3.0, 'Below target on pipeline'),
    (7, 2023, 3.4, 'Recovered in H2'),
    (8, 2022, 4.4, 'Award-winning campaign'),
    (8, 2023, 4.7, 'Leading the team'),
    (9, 2022, 4.0, 'Accurate audits'),
    (9, 2023, 4.3, 'Process improvements shipped'),
    (10, 2022, 4.1, 'Responsive and fair'),
    (10, 2023, 4.5, 'Excellent employee relations');
