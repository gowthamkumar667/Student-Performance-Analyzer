
import json
import os

FILE_NAME = "students.json"

subjects = [
    "Python",
    "Mathematics",
    "Data Science",
    "DBMS",
    "Computer Networks"
]


def load_students():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as file:
                return json.load(file)
        except json.JSONDecodeError:
            return []
    return []


def save_students(students):
    with open(FILE_NAME, "w") as file:
        json.dump(students, file, indent=4)


def calculate_grade(mark):
    if mark >= 90:
        return "O"
    elif mark >= 80:
        return "A+"
    elif mark >= 70:
        return "A"
    elif mark >= 60:
        return "B+"
    elif mark >= 50:
        return "B"
    elif mark >= 40:
        return "C"
    else:
        return "RA"


def get_marks(subject):
    while True:
        try:
            mark = float(input(f"Enter {subject} marks: "))
            if 0 <= mark <= 100:
                return mark
            print("Enter marks between 0 and 100.")
        except ValueError:
            print("Enter a valid number.")


def add_student(students):
    print("\n========== ADD NEW STUDENT ==========")

    name = input("Enter Student Name: ").strip()
    roll_number = input("Enter Roll Number: ").strip()

    if not name or not roll_number:
        print("Name and roll number cannot be empty.")
        return

    if any(s["roll_number"] == roll_number for s in students):
        print("Roll Number already exists!")
        return

    marks = {}

    for subject in subjects:
        marks[subject] = get_marks(subject)

    total = sum(marks.values())
    average = total / len(subjects)
    percentage = (total / 500) * 100
    grade = calculate_grade(percentage)

    status = "PASS" if all(mark >= 40 for mark in marks.values()) else "FAIL"

    student = {
        "name": name,
        "roll_number": roll_number,
        "marks": marks,
        "total": total,
        "average": average,
        "percentage": percentage,
        "grade": grade,
        "status": status
    }

    students.append(student)
    save_students(students)

    print("\nStudent added successfully!")
    print("Total Marks:", total, "/ 500")
    print("Average:", round(average, 2))
    print("Percentage:", round(percentage, 2), "%")
    print("Grade:", grade)
    print("Result:", status)


def view_students(students):
    print("\n========== ALL STUDENT RECORDS ==========")

    if not students:
        print("No student records found.")
        return

    for student in students:
        print("\nName:", student["name"])
        print("Roll Number:", student["roll_number"])
        print("Total Marks:", student["total"], "/ 500")
        print("Percentage:", student["percentage"], "%")
        print("Grade:", student["grade"])
        print("Result:", student["status"])


def search_student(students):
    print("\n========== SEARCH STUDENT ==========")

    roll_number = input("Enter Roll Number: ").strip()

    for student in students:
        if student["roll_number"] == roll_number:
            print("\nStudent Found!")
            print("Name:", student["name"])
            print("Roll Number:", student["roll_number"])

            print("\nSubject-wise Marks:")

            for subject, mark in student["marks"].items():
                print(subject, ":", mark, "| Grade:", calculate_grade(mark))

            print("\nTotal Marks:", student["total"], "/ 500")
            print("Average:", student["average"])
            print("Percentage:", student["percentage"], "%")
            print("Overall Grade:", student["grade"])
            print("Result:", student["status"])
            return

    print("Student not found!")


def class_report(students):
    print("\n========== CLASS PERFORMANCE REPORT ==========")

    if not students:
        print("No student records available.")
        return

    total_class_marks = sum(s["total"] for s in students)
    class_average = total_class_marks / len(students)

    passed = sum(1 for s in students if s["status"] == "PASS")
    failed = len(students) - passed

    pass_percentage = (passed / len(students)) * 100
    topper = max(students, key=lambda s: s["total"])

    print("Total Students:", len(students))
    print("Passed Students:", passed)
    print("Failed Students:", failed)
    print("Class Average:", round(class_average, 2))
    print("Pass Percentage:", round(pass_percentage, 2), "%")
    print("Class Topper:", topper["name"])
    print("Topper Marks:", topper["total"], "/ 500")

    print("\n========== SUBJECT-WISE ANALYSIS ==========")

    for subject in subjects:
        subject_marks = [s["marks"][subject] for s in students]

        average = sum(subject_marks) / len(subject_marks)
        highest = max(subject_marks)
        lowest = min(subject_marks)

        subject_toppers = [
            s["name"] for s in students
            if s["marks"][subject] == highest
        ]

        print("\nSubject:", subject)
        print("Average Marks:", round(average, 2))
        print("Highest Marks:", highest)
        print("Topper:", ", ".join(subject_toppers))
        print("Lowest Marks:", lowest)


def main():
    students = load_students()

    while True:
        print("\n" + "=" * 45)
        print("       STUDENT PERFORMANCE ANALYZER")
        print("=" * 45)

        print("\n1. Add New Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Class Performance Report")
        print("5. Exit")

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == "1":
            add_student(students)

        elif choice == "2":
            view_students(students)

        elif choice == "3":
            search_student(students)

        elif choice == "4":
            class_report(students)

        elif choice == "5":
            print("\nThank you for using Student Performance Analyzer!")
            break

        else:
            print("Invalid choice! Enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
