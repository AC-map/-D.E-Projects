import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from database_password import my_password
# #Create the database

# def create_database(dbname,user,password,host="localhost",port = 5432):
#     try:
#         #connect to the default 'postgres' admin database
#         conn = psycopg2.connect(
#             dbname = "postgres",
#             user = user,
#             password = password,
#             host = host,
#             port = port   
#         )
#         cursor = conn.cursor
# def create_database(dbname,user,password,host = "localhost",port = 5432):
#     #Create database(if not exists)
def create_database(dbname, user, password, host="localhost", port=5432):
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user=user,
            password=password,
            host=host,
            port=port
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{dbname}';")
        exists = cursor.fetchone()

        if not exists:
            cursor.execute(f"CREATE DATABASE {dbname};")
            print(f"Database '{dbname}' created successfully.")
        else:
            print(f"Database '{dbname}' already exists.")

        cursor.close()
        conn.close()

    except Exception as e:
        print("Error creating database:", e)



# CONNECT TO DATABASE

def connect_db(dbname, user, password, host="localhost", port=5432):
    try:
        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        cursor = conn.cursor()
        print(f"Connected to database '{dbname}' successfully.")
        return conn, cursor
    except Exception as e:
        print("Error connecting to database:", e)
        return None, None



# TABLE CREATION

def create_employees_table(conn, cursor):
    try:
        query = """
        CREATE TABLE IF NOT EXISTS employees (
            id SERIAL PRIMARY KEY,
            name VARCHAR(50),
            position VARCHAR(50),
            salary NUMERIC
        );
        """
        cursor.execute(query)
        conn.commit()
        print("Table 'employees' created successfully with the fields: name, position and salary.")
    except Exception as e:
        print("Error creating table:", e)
        conn.rollback()



# CRUD OPERATIONS


def create_employee(conn, cursor, name, position, salary):
    try:
        query = """
            INSERT INTO employees (name, position, salary)
            VALUES (%s, %s, %s) RETURNING id;
        """
        cursor.execute(query, (name, position, salary))
        emp_id = cursor.fetchone()[0]
        conn.commit()
        print(f"Employee added with ID: {emp_id}")
    except Exception as e:
        print("Error creating employee:", e)
        conn.rollback()


def read_employee(cursor, emp_id):
    try:
        query = "SELECT * FROM employees WHERE id = %s;"
        cursor.execute(query, (emp_id,))
        record = cursor.fetchone()
        print("Employee Details:", record)
        return record
    except Exception as e:
        print("Error reading employee:", e)


def update_employee(conn, cursor, emp_id, name=None, position=None, salary=None):
    try:
        query = """
            UPDATE employees
            SET name = COALESCE(%s, name),
                position = COALESCE(%s, position),
                salary = COALESCE(%s, salary)
            WHERE id = %s;
        """
        cursor.execute(query, (name, position, salary, emp_id))
        conn.commit()
        print(f"Employee ID {emp_id} updated successfully.")
    except Exception as e:
        print("Error updating employee:", e)
        conn.rollback()


def delete_employee(conn, cursor, emp_id):
    try:
        query = "DELETE FROM employees WHERE id = %s;"
        cursor.execute(query, (emp_id,))
        conn.commit()
        print(f"Employee ID {emp_id} deleted successfully.")
    except Exception as e:
        print("Error deleting employee:", e)
        conn.rollback()



# CLOSE CONNECTION

def close_db(conn, cursor):
    try:
        cursor.close()
        conn.close()
        print("Database connection closed.")
    except:
        pass



# MENU SYSTEM

def menu(conn, cursor):
    while True:
        print("\n====== EMPLOYEE MANAGEMENT SYSTEM ======")
        print("1. Add Employee")
        print("2. View Employee")
        print("3. Update Employee")
        print("4. Delete Employee")
        print("5. Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            name = input("Enter name: ")
            position = input("Enter position: ")
            salary = input("Enter salary: ")
            create_employee(conn, cursor, name, position, salary)

        elif choice == "2":
            emp_id = input("Enter employee ID: ")
            read_employee(cursor, emp_id)

        elif choice == "3":
            emp_id = input("Enter employee ID: ")
            name = input("Enter new name (leave blank to skip): ") or None
            position = input("Enter new position (leave blank to skip): ") or None
            salary = input("Enter new salary (leave blank to skip): ") or None
            update_employee(conn, cursor, emp_id, name, position, salary)

        elif choice == "4":
            emp_id = input("Enter employee ID: ")
            delete_employee(conn, cursor, emp_id)

        elif choice == "5":
            print("Exiting program...")
            break

        else:
            print("Invalid option. Try again.")



# MAIN PROGRAM

if __name__ == "__main__":
    DB_NAME = "testdb"
    USER = "postgres"
    PASSWORD = my_password

    # Create database
    create_database(DB_NAME, USER, PASSWORD)

    # Connect to DB
    conn, cursor = connect_db(DB_NAME, USER, PASSWORD)

    if conn:
        # Create table
        create_employees_table(conn, cursor)

        # Launch menu
        menu(conn, cursor)

        # Close connection
        close_db(conn, cursor)   