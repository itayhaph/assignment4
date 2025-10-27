from persistence import *
from dbtools import *

def main():
    print("Activities")
    stmt_Activities = Dao.findOrdered()
    stmt_Activities ="SELECT * FROM activities ORDER BY date"
    activities = repo.execute_command(stmt_Activities)
    for activity in activities:
        print(activity)

    print("Branches")
    stmt_Branches="SELECT * FROM branches ORDER BY id"
    branches = repo.execute_command(stmt_Branches)
    for branch in branches:
        print(branch)

    print("Employees")
    stmt_Employees="SELECT * FROM employees ORDER BY id"
    employees = repo.execute_command(stmt_Employees)
    for employee in employees:
        print(employee)

    print("Products")
    stmt_Products="SELECT * FROM products ORDER BY id"
    products = repo.execute_command(stmt_Products)
    for product in products:
        print(product)

    print("Suppliers")
    stmt_Suppliers="SELECT * FROM suppliers ORDER BY id"
    suppliers = repo.execute_command(stmt_Suppliers)
    for supplier in suppliers:
        print(supplier)

    """ - This selects the name and salary of employees from the employees table 
          and the location of their associated branch from the branches table
        - Calculates the total sales income for each employee
        - if 'SUM(-activities.quantity * products.price)' is NULL- 'IFNULL' replaces this value with 0
        - employees is the main table as the main table 
    """
    print("Employees report")
    employee_report_query = """
        SELECT employees.name, employees.salary, branches.location, 
               IFNULL(SUM(-activities.quantity * products.price), 0) AS total_sales_income
        FROM employees
        LEFT JOIN branches ON employees.branche = branches.id
        LEFT JOIN activities ON employees.id = activities.activator_id
        LEFT JOIN products ON activities.product_id = products.id
        GROUP BY employees.id
        ORDER BY employees.name
    """
    employee_report = repo.execute_command(employee_report_query)
    for report in employee_report:
        print(f"{report[0]} {report[1]} {report[2]} {report[3]}")

    """
    Activities report-
    if activities.quantity < 0 then the activitiy is of type sale and we want the column name to be 'seller'
    if activities.quantity > 0 then the activitiy is of type supply and we want the column name to be 'supplier'
    selecting from 'activities' table join on products,employees,suppliers tables based on the right key's
    """
    print("Activities report")
    activity_report_query = """
        SELECT activities.date, products.description, activities.quantity, 
               CASE WHEN activities.quantity < 0 THEN employees.name ELSE NULL END AS seller,
               CASE WHEN activities.quantity > 0 THEN suppliers.name ELSE NULL END AS supplier
        FROM activities
        LEFT JOIN products ON activities.product_id = products.id
        LEFT JOIN employees ON activities.activator_id = employees.id
        LEFT JOIN suppliers ON activities.activator_id = suppliers.id
        ORDER BY activities.date
    """
    activity_report = repo.execute_command(activity_report_query)
    for report in activity_report:
        print(report)

if __name__ == '__main__':
    main()
