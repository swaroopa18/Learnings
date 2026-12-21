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

