-- create
CREATE TABLE employees (
    emp_id INT PRIMARY KEY,
    emp_name VARCHAR(50),
    department VARCHAR(50),
    salary NUMERIC(10,2)
);

-- insert
INSERT INTO employees (emp_id, emp_name, department, salary)
VALUES
(1, 'Rahul', 'IT', 60000),
(2, 'Priya', 'HR', 45000),
(3, 'Amit', 'IT', 75000),
(4, 'Sneha', 'HR', 55000),
(5, 'Karan', 'Sales', 40000),
(6, 'Neha', 'IT', 80000),
(7, 'Arjun', 'Sales', 50000),
(8, 'Pooja', 'HR', 60000),
(9, 'Radha', 'HR', 80000);

-- -- fetch 
-- avg saalry for department
SELECT department, avg(salary) as average_salary
 from employees
 group by department
  having avg(salary) > 50000
  order by average_salary desc;

-- second highest salary
SELECT distinct emp_name, salary
FROM employees
ORDER BY salary DESC
limit 1 offset 1;

-- count number of employees
select department, count(*) as emp_count
 from employees group by department having count(emp_name) > 2 order by emp_count;

-- employee with more than avg salary
select * from employees where salary > (select avg(salary) from employees);

CREATE TABLE employees (
    emp_id INT PRIMARY KEY,
    emp_name VARCHAR(50),
    department_id INT
);

INSERT INTO employees (emp_id, emp_name, department_id)
VALUES
(1, 'Rahul', 101),
(2, 'Priya', 102),
(3, 'Amit', 101),
(4, 'Sneha', 103),
(5, 'Karan', 104);


CREATE TABLE departments (
    department_id INT PRIMARY KEY,
    department_name VARCHAR(50)
);

INSERT INTO departments (department_id, department_name)
VALUES
(101, 'IT'),
(102, 'HR'),
(103, 'Finance'),
(105, 'Marketing');

select e.emp_name, d.department_name from employees as e
 left join departments as d on e.department_id = d.department_id



-- 27/12/2026

CREATE TABLE Employees (
    emp_id INT PRIMARY KEY,
    name VARCHAR(50),
    department VARCHAR(50),
    job_title VARCHAR(50),
    salary INT,
    hire_date DATE,
    manager_id INT
);

INSERT INTO Employees (emp_id, name, department, job_title, salary, hire_date, manager_id) VALUES
(1, 'Alice',   'Engineering', 'VP Engineering',    150000, '2019-03-15', NULL),
(2, 'Bob',     'Engineering', 'Senior Dev',        110000, '2020-07-01', 1),
(3, 'Charlie', 'Engineering', 'Senior Dev',        105000, '2021-01-20', 1),
(4, 'David',   'Engineering', 'Junior Dev',         75000, '2022-06-10', 2),
(5, 'Eva',     'Engineering', 'Junior Dev',         72000, '2023-02-14', 2),
(6, 'Frank',   'Engineering', 'QA Engineer',        68000, '2023-08-01', 3),
(7, 'Grace',   'Sales',       'Sales Director',    130000, '2019-11-05', NULL),
(8, 'Hannah',  'Sales',       'Account Executive',  85000, '2021-04-12', 7),
(9, 'Ian',     'Sales',       'Account Executive',  82000, '2022-09-18', 7),
(10,'Jack',    'Sales',       'SDR',                55000, '2023-05-22', 8),
(11,'Karen',   'Sales',       'SDR',                52000, '2024-01-10', 8),
(12,'Leo',     'HR',          'HR Manager',         90000, '2020-02-28', NULL),
(13,'Mia',     'HR',          'Recruiter',          62000, '2022-11-03', 12),
(14,'Noah',    'Marketing',   'Marketing Lead',     95000, '2021-08-19', NULL),
(15,'Olivia',  'Marketing',   'Content Writer',     58000, '2023-03-07', 14);



-- Write a SQL query to find the average, minimum, and maximum salary for each job_title.
select department, count(*),
MAX(salary) as maximum_salary,
MIN(salary) as minimum_salary,
ROUND(AVG(salary), 2) as average_salary
from Employees group by department;


-- Write a SQL query to calculate the total salary expenditure for each department.
select department, count(*),
SUM(salary) as total_expenditure
from Employees group by department;

-- Write a SQL query to count how many employees hold each job_title within each department.
SELECT
    department,
    job_title,
    COUNT(*) AS total_employees
FROM employees
    GROUP BY department,job_title
ORDER BY department, job_title;

-- Write a SQL query to find all departments that have more than 4 employees.
select department, count(*) as total_employees from Employees group by department having count(*)>4;

-- Write a SQL query to find the average salary by department only for employees hired after 2022-01-01, and display only those departments where that average salary is greater than 60000.
select department, round(avg(salary),2) from Employees where hire_date>'2022-01-01' group by department having round(avg(salary),2)>60000;
select department, round(avg(salary),2) from (select * from Employees where hire_date>'2022-01-01') group by department having round(avg(salary),2)>60000;

-- Write a SQL query to find the total number of employees hired in each year.

SELECT 
    EXTRACT(YEAR FROM hire_date) AS hire_year,
    COUNT(*) AS total_employees
FROM employees
GROUP BY EXTRACT(YEAR FROM hire_date)
ORDER BY hire_year;

-- Conditional Counting: In a single query, show each department along with:

-- the count of employees earning above 80000, and
-- the count of employees earning 80000 or below.
SELECT
    department,
    SUM(CASE
        WHEN salary > 80000 THEN 1
        ELSE 0
    END) AS employees_above_80000,

    SUM(CASE
        WHEN salary <= 80000 THEN 1
        ELSE 0
    END) AS employees_80000_or_below

FROM employees
GROUP BY department
ORDER BY department;

-- Write a SQL query to retrieve the top 3 departments with the highest total salary budget, ordered from highest to lowest.
select department, sum(salary) from Employees group by department order by sum(salary) desc limit 3;
-- Write a SQL query to count the number of employees reporting to each manager_id, excluding employees who do not have a manager
select manager_id, count(*) from Employees where manager_id is not NULL group by manager_id;

-- Write a SQL query that returns each employee's name, department, salary, the average salary of their department (rounded to 2 decimals), and the difference between their salary and their department's average salary.
select name, department, salary,
 round(avg(salary) over (partition by department), 2) as avg_salary,
 round(salary - AVG(salary) over (partition by department), 2) as diff_from_avg
  from Employees order by department;

-- Department Salary Ranking: Write a SQL query that returns each employee's name, department, salary, and their salary rank within their department (where the highest earner gets rank 1). Use either RANK() or DENSE_RANK().
    SELECT
        name,
        department,
        salary,
        DENSE_RANK() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) AS salary_rank
    FROM employees
    ORDER BY department, salary_rank;

--  Top 2 Earners Per Department: Write a SQL query to return only the top 2 highest-paid employees in each department, showing their name, department, salary, and row number (rn).

WITH ranked_employees AS (
    SELECT
        name,
        department,
        salary,
        ROW_NUMBER() OVER (
            PARTITION BY department
            ORDER BY salary DESC
        ) AS rn
    FROM employees
)
SELECT
    name,
    department,
    salary,
    rn
FROM ranked_employees
WHERE rn <= 2
ORDER BY department, rn;


SELECT name, department, salary, rn
FROM (
    SELECT
        name,
        department,
        salary,
        ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) AS rn
    FROM employees
) t
WHERE rn <= 2
ORDER BY department, rn;


-- Write a SQL query that returns each employee's name, department, hire_date, salary, and a running total of salaries within their department ordered by hire_date.
SELECT 
    name,
    department,
    hire_date,
    salary,
    SUM(salary) OVER (
        PARTITION BY department 
        ORDER BY hire_date
    ) AS running_total_salary
FROM Employees
ORDER BY department, hire_date;

-- Write a SQL query that returns each employee's name, department, hire_date, salary, and the salary of the person hired immediately before them in the same department (prev_salary).
SELECT 
    name,
    department,
    hire_date,
    salary,
    LAG(salary) OVER (
        PARTITION BY department 
        ORDER BY hire_date
    ) AS prev_salary
FROM Employees
ORDER BY department, hire_date;

-- Write a SQL query that returns each employee's name, department, hire_date, and the name of the next person hired in the same department (next_hire).
SELECT 
    name,
    department,
    hire_date,
    LEAD(name) OVER (
        PARTITION BY department 
        ORDER BY hire_date
    ) AS next_hire
FROM Employees
ORDER BY department, hire_date;


-- Write a SQL query to return each employee's name, department, salary, and their department's location, only for employees whose department exists in the Departments table.
CREATE TABLE Departments (
    dept_id INT PRIMARY KEY,
    dept_name VARCHAR(50),
    location VARCHAR(50)
);

INSERT INTO Departments (dept_id, dept_name, location) VALUES
(1, 'Engineering', 'Bangalore'),
(2, 'Sales',       'Hyderabad'),
(3, 'HR',          'Mumbai'),
(4, 'Legal',       'Delhi'); -- No employees in Legal yet!

SELECT e.name, e.department, d.location
FROM Employees e
INNER JOIN Departments d ON e.department = d.dept_name;

-- Write a SQL query to return every employee's name, department, and their department's location—even if their department isn't listed in the Departments table (so Noah and Olivia appear with NULL for location).

SELECT e.name, e.department, d.location
FROM Employees e
LEFT JOIN Departments d ON e.department = d.dept_name;

-- Write a SQL query that returns only the employees (name, department) whose department does not exist in the Departments table (i.e., only Noah and Olivia).

SELECT e.name, e.department
FROM Employees e
LEFT JOIN Departments d ON e.department = d.dept_name
WHERE d.dept_name IS NULL;

-- Write a SQL query that returns every department's dept_name and location, along with the employee names in it—making sure Legal still appears even though it has no employees (name will be NULL).
SELECT d.dept_name, d.location, e.name
FROM Employees e
RIGHT JOIN Departments d ON e.department = d.dept_name;
