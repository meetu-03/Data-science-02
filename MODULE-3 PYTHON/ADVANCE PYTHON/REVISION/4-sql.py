import sqlite3


conn=sqlite3.connect("employe.db")


cur=conn.cursor()

cur.execute(""" CREATE TABLE IF NOT EXISTS EMPLOYEE(EMPLOYEE_ID AUTO INCREMENT PRIMARY KEY,
EMPLOYEE_NAME VARCHAR(255),
MOBILE_NO INT)

""")

print("tablae created succesfully")


# input data


emp_name = input("ENTER EMPLOYEE NAME: ")
mobile_no = input("ENTER MOBILE NUMBER: ")

cur.execute("""
INSERT INTO EMPLOYEE (EMPLOYEE_NAME, MOBILE_NO)
VALUES (?, ?)
""", (emp_name, mobile_no))

conn.commit()

print("EMPLOYEE DATA INSERTED SUCCESSFULLY!")