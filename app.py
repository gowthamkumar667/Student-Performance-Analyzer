import json
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide"
)

DATA_FILE = Path(__file__).with_name("students.json")
SUBJECTS = [
    "Python",
    "Mathematics",
    "Data Science",
    "DBMS",
    "Computer Networks"
]
TOTAL_MAX = 500


def load_students():
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        return []

    if not isinstance(data, list):
        return []

    records = []

    for item in data:
        if not isinstance(item, dict):
            continue

        marks_data = item.get("marks", {})
        if not isinstance(marks_data, dict):
            marks_data = {}

        marks = {}

        for subject in SUBJECTS:
            try:
                marks[subject] = float(marks_data.get(subject, 0))
            except (TypeError, ValueError):
                marks[subject] = 0.0

        result = calculate_result(marks)

        records.append({
            "name": str(item.get("name", "Unknown")),
            "roll": str(item.get("roll", item.get("roll_number", ""))),
            "marks": marks,
            **result
        })

    return records


def save_students():
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(students, file, indent=4, ensure_ascii=False)


def calculate_grade(percentage):
    if percentage >= 90:
        return "O"
    if percentage >= 80:
        return "A+"
    if percentage >= 70:
        return "A"
    if percentage >= 60:
        return "B+"
    if percentage >= 50:
        return "B"
    if percentage >= 40:
        return "C"
    return "F"


def calculate_result(marks):
    total = sum(float(mark) for mark in marks.values())
    percentage = total / TOTAL_MAX * 100

    return {
        "total": round(total, 2),
        "percentage": round(percentage, 2),
        "grade": calculate_grade(percentage),
        "status": "PASS" if all(float(mark) >= 40 for mark in marks.values()) else "FAIL"
    }


def student_table(records):
    if not records:
        st.info("No student records available.")
        return

    rows = []

    for student in records:
        rows.append({
            "Name": student["name"],
            "Roll Number": student["roll"],
            "Total Marks": student["total"],
            "Percentage": f'{student["percentage"]:.2f}%',
            "Grade": student["grade"],
            "Result": student["status"]
        })

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True
    )


def show_student(student):
    st.subheader("Student Details")

    left, right = st.columns(2)
    left.write("**Name:** " + student["name"])
    right.write("**Roll Number:** " + student["roll"])

    st.subheader("Subject-wise Marks")

    subject_rows = [
        {
            "Subject": subject,
            "Marks": mark,
            "Maximum Marks": 100
        }
        for subject, mark in student["marks"].items()
    ]

    st.dataframe(
        subject_rows,
        use_container_width=True,
        hide_index=True
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Marks", f'{student["total"]:.2f}/500')
    c2.metric("Percentage", f'{student["percentage"]:.2f}%')
    c3.metric("Grade", student["grade"])
    c4.metric("Result", student["status"])


students = load_students()

st.markdown("""
<style>
.stApp {
    background: #101827;
}
[data-testid="stSidebar"] {
    background: #201f1d;
}
h1, h2, h3, p, label {
    color: #f8fafc;
}
[data-testid="stMetric"] {
    background: #202f49;
    border: 1px solid #2c3d59;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricLabel"] {
    color: #dbeafe;
}
[data-testid="stMetricValue"] {
    color: #ffffff;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🎓 Student Analyzer")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Student",
        "View Students",
        "Search Student",
        "Edit / Delete",
        "Performance Analysis"
    ]
)

st.sidebar.divider()
st.sidebar.info("Developed using Python and Streamlit")
st.sidebar.caption("Student Performance Analyzer | Python Project")


if page == "Dashboard":

    st.title("🎓 Student Performance Analyzer")
    st.caption("Academic Performance Monitoring System")
    st.header("📊 Academic Dashboard")

    total_students = len(students)

    passed = sum(
        student["status"] == "PASS"
        for student in students
    )

    failed = total_students - passed

    class_average = (
        sum(student["percentage"] for student in students) / total_students
        if total_students else 0
    )

    pass_percentage = (
        passed / total_students * 100
        if total_students else 0
    )

    topper = max(
        students,
        key=lambda student: student["total"]
    ) if students else None

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Students", total_students)
    c2.metric("Passed Students", passed)
    c3.metric("Failed Students", failed)
    c4.metric("Class Average", f"{class_average:.2f}%")

    c5, c6 = st.columns(2)

    c5.metric("Pass Percentage", f"{pass_percentage:.2f}%")
    c6.metric(
        "Class Topper",
        topper["name"] if topper else "N/A"
    )

    st.divider()
    st.subheader("📋 Student Records")

    student_table(students)

    if topper:
        st.success(
            f'🏆 Class Topper: {topper["name"]} — {topper["total"]:.2f}/500'
        )


elif page == "Add Student":

    st.title("➕ Add New Student")

    with st.form("add_student_form"):

        name = st.text_input("Student Name")
        roll = st.text_input("Roll Number")

        st.subheader("Enter Subject Marks")

        marks = {}
        columns = st.columns(2)

        for index, subject in enumerate(SUBJECTS):

            with columns[index % 2]:

                marks[subject] = st.number_input(
                    subject,
                    min_value=0.0,
                    max_value=100.0,
                    value=0.0,
                    step=1.0,
                    key=f"add_{subject}"
                )

        submitted = st.form_submit_button(
            "Add Student",
            use_container_width=True
        )

    if submitted:

        if not name.strip() or not roll.strip():

            st.error("Please enter student name and roll number.")

        elif any(
            student["roll"] == roll.strip()
            for student in students
        ):

            st.error("Roll number already exists.")

        else:

            result = calculate_result(marks)

            students.append({
                "name": name.strip(),
                "roll": roll.strip(),
                "marks": marks,
                **result
            })

            save_students()

            st.success("Student added successfully!")
            st.rerun()


elif page == "View Students":

    st.title("📋 All Student Records")

    student_table(students)

    if students:

        st.divider()

        for student in students:

            with st.expander(
                f'{student["name"]} — {student["roll"]}'
            ):

                show_student(student)


elif page == "Search Student":

    st.title("🔍 Search Student")

    roll = st.text_input("Enter Roll Number")

    if st.button("Search Student", use_container_width=True):

        found = next(
            (
                student
                for student in students
                if student["roll"] == roll.strip()
            ),
            None
        )

        if found:

            st.success("Student Found!")
            show_student(found)

        else:

            st.error("Student not found.")


elif page == "Edit / Delete":

    st.title("✏️ Manage Student Records")

    if students:

        selected_roll = st.selectbox(
            "Select Roll Number",
            [student["roll"] for student in students]
        )

        student = next(
            item
            for item in students
            if item["roll"] == selected_roll
        )

        action = st.radio(
            "Choose Action",
            ["Edit Student", "Delete Student"],
            horizontal=True
        )

        if action == "Edit Student":

            with st.form("edit_student_form"):

                name = st.text_input(
                    "Student Name",
                    value=student["name"]
                )

                marks = {}

                for subject in SUBJECTS:

                    marks[subject] = st.number_input(
                        subject,
                        min_value=0.0,
                        max_value=100.0,
                        value=float(student["marks"][subject]),
                        step=1.0,
                        key=f"edit_{selected_roll}_{subject}"
                    )

                update = st.form_submit_button("Update Student")

            if update:

                if not name.strip():

                    st.error("Student name cannot be empty.")

                else:

                    student.update({
                        "name": name.strip(),
                        "marks": marks,
                        **calculate_result(marks)
                    })

                    save_students()

                    st.success("Student updated successfully!")
                    st.rerun()

        else:

            st.warning(
                f'You are about to delete {student["name"]}.'
            )

            confirm = st.checkbox("Confirm deletion")

            if st.button("Delete Student", type="primary"):

                if confirm:

                    students = [
                        item
                        for item in students
                        if item["roll"] != selected_roll
                    ]

                    save_students()

                    st.success("Student deleted successfully!")
                    st.rerun()

                else:

                    st.error("Please confirm deletion.")

    else:

        st.info("No student records available.")


elif page == "Performance Analysis":

    st.title("📈 Performance Analysis")

    if students:

        topper = max(
            students,
            key=lambda student: student["total"]
        )

        lowest = min(
            students,
            key=lambda student: student["total"]
        )

        c1, c2 = st.columns(2)

        c1.metric("Class Topper", topper["name"])
        c2.metric("Lowest Performer", lowest["name"])

        st.divider()
        st.subheader("🏆 Student Performance Comparison")

        comparison = {
            student["name"] + " (" + student["roll"] + ")":
            student["percentage"]
            for student in students
        }

        st.bar_chart(comparison)

        for student in sorted(
            students,
            key=lambda item: item["percentage"],
            reverse=True
        ):

            st.write(
                f'{student["name"]} — {student["percentage"]:.2f}%'
            )

            st.progress(
                min(student["percentage"] / 100, 1.0)
            )

        st.divider()
        st.subheader("📚 Subject-wise Performance")

        subject_summary = []

        for subject in SUBJECTS:

            values = [
                student["marks"][subject]
                for student in students
            ]

            highest = max(values)
            lowest_mark = min(values)
            average = sum(values) / len(values)

            subject_toppers = [
                student["name"]
                for student in students
                if student["marks"][subject] == highest
            ]

            subject_summary.append({
                "Subject": subject,
                "Average Marks": round(average, 2),
                "Highest Marks": highest,
                "Lowest Marks": lowest_mark,
                "Top Scorer": ", ".join(subject_toppers)
            })

        st.dataframe(
            subject_summary,
            use_container_width=True,
            hide_index=True
        )

        chart_data = {
            subject: sum(
                student["marks"][subject]
                for student in students
            ) / len(students)
            for subject in SUBJECTS
        }

        st.subheader("Subject Average Chart")
        st.bar_chart(chart_data)

    else:

        st.warning("Add students to view performance analysis.")