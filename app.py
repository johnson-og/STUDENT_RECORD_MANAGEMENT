import streamlit as st
import sqlite3
import pandas as pd

# --------------------------
# Database Connection
# --------------------------
conn = sqlite3.connect("student.db", check_same_thread=False)
cursor = conn.cursor()

# --------------------------
# Create Table
# --------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    course TEXT,
    marks REAL
)
""")
conn.commit()

# --------------------------
# Functions
# --------------------------

def add_student(name, age, gender, course, marks):
    cursor.execute("""
    INSERT INTO students(name, age, gender, course, marks)
    VALUES(?,?,?,?,?)
    """,(name, age, gender, course, marks))
    conn.commit()


def view_students():
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    return data


def delete_student(student_id):
    cursor.execute("DELETE FROM students WHERE id=?",(student_id,))
    conn.commit()


def update_student(student_id, name, age, gender, course, marks):
    cursor.execute("""
    UPDATE students
    SET name=?, age=?, gender=?, course=?, marks=?
    WHERE id=?
    """,(name, age, gender, course, marks, student_id))
    conn.commit()


def search_student(name):
    cursor.execute("""
    SELECT * FROM students
    WHERE name LIKE ?
    """,('%'+name+'%',))
    return cursor.fetchall()


# --------------------------
# Streamlit UI
# --------------------------

st.set_page_config(page_title="Student Record Management", page_icon="🎓", layout="wide")

st.title("🎓 Student Record Management System")

menu = [
    "Home",
    "Add Student",
    "View Students",
    "Search Student",
    "Update Student",
    "Delete Student"
]

choice = st.sidebar.selectbox("Menu", menu)

# --------------------------
# Home
# --------------------------

if choice == "Home":

    st.header("Dashboard")

    data = view_students()

    df = pd.DataFrame(
        data,
        columns=["ID","Name","Age","Gender","Course","Marks"]
    )

    st.metric("Total Students", len(df))

    if len(df) > 0:

        st.metric("Average Marks", round(df["Marks"].mean(),2))

        topper = df.loc[df["Marks"].idxmax()]

        st.metric("Topper", topper["Name"])

        st.dataframe(df, use_container_width=True)

# --------------------------
# Add Student
# --------------------------

elif choice == "Add Student":

    st.header("Add New Student")

    name = st.text_input("Student Name")

    age = st.number_input("Age",18,60)

    gender = st.selectbox(
        "Gender",
        ["Male","Female","Other"]
    )

    course = st.text_input("Course")

    marks = st.number_input(
        "Marks",
        0.0,
        100.0
    )

    if st.button("Add Student"):

        if name != "" and course != "":

            add_student(name, age, gender, course, marks)

            st.success("Student Added Successfully!")

        else:
            st.error("Fill all fields")

# --------------------------
# View Students
# --------------------------

elif choice == "View Students":

    st.header("All Students")

    data = view_students()

    df = pd.DataFrame(
        data,
        columns=["ID","Name","Age","Gender","Course","Marks"]
    )

    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode()

    st.download_button(
        "Download CSV",
        csv,
        "students.csv",
        "text/csv"
    )

# --------------------------
# Search Student
# --------------------------

elif choice == "Search Student":

    st.header("Search Student")

    keyword = st.text_input("Enter Name")

    if st.button("Search"):

        result = search_student(keyword)

        df = pd.DataFrame(
            result,
            columns=["ID","Name","Age","Gender","Course","Marks"]
        )

        st.dataframe(df, use_container_width=True)

# --------------------------
# Update Student
# --------------------------

elif choice == "Update Student":

    st.header("Update Student")

    data = view_students()

    ids = [row[0] for row in data]

    if len(ids)==0:
        st.warning("No Student Available")

    else:

        selected = st.selectbox("Select Student ID", ids)

        student = [row for row in data if row[0]==selected][0]

        name = st.text_input(
            "Name",
            student[1]
        )

        age = st.number_input(
            "Age",
            18,
            60,
            student[2]
        )

        gender = st.selectbox(
            "Gender",
            ["Male","Female","Other"],
            index=["Male","Female","Other"].index(student[3])
        )

        course = st.text_input(
            "Course",
            student[4]
        )

        marks = st.number_input(
            "Marks",
            0.0,
            100.0,
            float(student[5])
        )

        if st.button("Update"):

            update_student(
                selected,
                name,
                age,
                gender,
                course,
                marks
            )

            st.success("Student Updated Successfully")

# --------------------------
# Delete Student
# --------------------------

elif choice == "Delete Student":

    st.header("Delete Student")

    data = view_students()

    ids = [row[0] for row in data]

    if len(ids)==0:
        st.warning("No Student Available")

    else:

        selected = st.selectbox(
            "Select Student ID",
            ids
        )

        if st.button("Delete"):

            delete_student(selected)

            st.success("Student Deleted Successfully")
