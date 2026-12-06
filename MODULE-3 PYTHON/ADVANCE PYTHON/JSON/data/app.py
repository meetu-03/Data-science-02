
import json
import os

# JSON file
file = "students.json"


# Load data from JSON file
def load_data():
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return []


# Save data to JSON file
def save_data(data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)


# Add student function
def add_student():
    students = load_data()

    sid = input("Enter Student ID: ")

    if any(s["id"] == sid for s in students):
        print("Student ID already exists!")
        return

    name = input("Enter Student Name: ")
    age = int(input("Enter Student Age: "))
    course = input("Enter Student Course: ")

    students.append({
        "id": sid,
        "name": name,
        "age": age,
        "course": course
    })

    save_data(students)

    print("Student added successfully!")


# Display all students
def display_students():
    students = load_data()

    if not students:
        print("No student records found.")
        return

    print("\n========== STUDENT RECORDS ==========")

    for s in students:
        print("------------------------------------")
        print("Student ID:", s["id"])
        print("Name:", s["name"])
        print("Age:", s["age"])
        print("Course:", s["course"])

    print("------------------------------------")



# Search student function
def search_student():
    students = load_data()

    sid = input("Enter Student ID to search: ")

    for s in students:
        if s["id"] == sid:
            print("\nStudent Found!")
            print("Student ID:", s["id"])
            print("Name:", s["name"])
            print("Age:", s["age"])
            print("Course:", s["course"])
            return

    print("Student not found!")


# Delete student function
def delete_student():
    students = load_data()

    sid = input("Enter Student ID to delete: ")

    for s in students:
        if s["id"] == sid:
            students.remove(s)
            save_data(students)
            print("Student deleted successfully!")
            return

    print("Student not found!")


# Main menu
while True:

    print("\n====================================")
    print("       STUDENT MANAGEMENT SYSTEM")
    print("====================================")

    print("1. Add Student")
    print("2. Display Students")
    print("3. Search Student")
    print("4. Delete Student")
    print("5. Exit")

    print("====================================")

    try:
        choice = int(input("ENTER YOUR CHOICE: "))

        if choice == 1:
            add_student()

        elif choice == 2:
            display_students()

        elif choice == 3:
            search_student()

        elif choice == 4:
            delete_student()

        elif choice == 5:
            print("Thank you for using Student Management System!")
            break

        else:
            print("Invalid choice. Please try again.")

    except ValueError:
        print("Please enter a valid number.")
