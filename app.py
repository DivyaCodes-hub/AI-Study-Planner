
import streamlit as st
import pandas as pd

from database import (
    create_tables,
    save_student,
    view_students,
    save_progress,
    view_progress,
    update_progress_status
)

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------
st.set_page_config(
    page_title="AI Study Planner",
    page_icon="📚",
    layout="wide"
)

create_tables()

# -------------------------------
# PROFESSIONAL DESIGN
# -------------------------------
st.markdown("""
<style>
.stApp {
    background-color: #F5F7FB;
}
[data-testid="stSidebar"] {
    background-color: #14213D;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 34px;
    font-weight: 750;
    color: #14213D;
}
.subtitle {
    color: #64748B;
    font-size: 15px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}
.stButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 20px;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# SIDEBAR NAVIGATION
# -------------------------------
st.sidebar.title("📚 STUDY PLANNER")
st.sidebar.caption("Your personal learning workspace")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Add Student",
        "View Students",
        "Add Study Progress",
        "View Study Progress",
        "Generate Study Plan",
        "Smart Recommendations",
        "Progress Analytics",
        "Update Progress"
    ]
)

st.sidebar.divider()
st.sidebar.caption("AI Study Planner | Version 1.0")

# -------------------------------
# COMMON DATA
# -------------------------------
students = view_students()

def student_label(student):
    return f"{student[1]} (ID: {student[0]})"

def get_all_progress():
    records = []
    for student in students:
        for record in view_progress(student[0]):
            records.append(record)
    return records

# -------------------------------
# DASHBOARD
# -------------------------------
if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Welcome to AI Study Planner</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="subtitle">Manage your learning journey in one place.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    all_progress = get_all_progress()

    total_students = len(students)
    total_topics = len(all_progress)

    completed = sum(
        1 for r in all_progress
        if r[4].strip().lower() == "completed"
    )

    pending = total_topics - completed
    percentage = (
        completed / total_topics * 100
        if total_topics else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Total Topics", total_topics)
    col3.metric("Completed Topics", completed)
    col4.metric("Overall Completion", f"{percentage:.1f}%")

    st.divider()

    st.subheader("Learning Overview")

    if total_topics:
        chart_data = pd.DataFrame({
            "Status": ["Completed", "Pending"],
            "Topics": [completed, pending]
        })
        st.bar_chart(
            chart_data.set_index("Status"),
            color="#2563EB"
        )
    else:
        st.info("No study progress available yet. Add students and topics to get started.")

    st.subheader("Recent Student Records")

    if students:
        student_data = pd.DataFrame(
            students,
            columns=["Student ID", "Name", "Course"]
        )
        st.dataframe(student_data, use_container_width=True, hide_index=True)
    else:
        st.info("No students registered yet.")

# -------------------------------
# ADD STUDENT
# -------------------------------
elif page == "Add Student":

    st.title("Student Registration")
    st.caption("Register a new student in the study planner.")

    with st.form("student_form"):
        name = st.text_input("Student Name")
        course = st.text_input("Course / Department")

        submitted = st.form_submit_button(
            "Register Student",
            use_container_width=True
        )

        if submitted:
            if name.strip() and course.strip():
                save_student(name.strip(), course.strip())
                st.success("Student registered successfully!")
                st.rerun()
            else:
                st.error("Please enter both student name and course.")

# -------------------------------
# VIEW STUDENTS
# -------------------------------
elif page == "View Students":

    st.title("Student Directory")
    st.caption("View all registered student records.")

    if students:
        df = pd.DataFrame(
            students,
            columns=["Student ID", "Name", "Course"]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No student records found.")

# -------------------------------
# ADD STUDY PROGRESS
# -------------------------------
elif page == "Add Study Progress":

    st.title("Add Study Progress")
    st.caption("Record subjects and learning topics.")

    if students:
        with st.form("progress_form"):

            selected_student = st.selectbox(
                "Select Student",
                students,
                format_func=student_label
            )

            subject = st.text_input("Subject")
            topic = st.text_input("Topic")

            status = st.selectbox(
                "Completion Status",
                ["Pending", "Completed"]
            )

            submitted = st.form_submit_button(
                "Save Progress",
                use_container_width=True
            )

            if submitted:
                if subject.strip() and topic.strip():
                    save_progress(
                        selected_student[0],
                        subject.strip(),
                        topic.strip(),
                        status
                    )
                    st.success("Study progress saved successfully!")
                else:
                    st.error("Please enter both subject and topic.")
    else:
        st.warning("Please register a student first.")

# -------------------------------
# VIEW STUDY PROGRESS
# -------------------------------
elif page == "View Study Progress":

    st.title("Study Progress Records")

    if students:
        selected_student = st.selectbox(
            "Select Student",
            students,
            format_func=student_label
        )

        progress = view_progress(selected_student[0])

        if progress:
            df = pd.DataFrame(
                progress,
                columns=[
                    "Progress ID",
                    "Student ID",
                    "Subject",
                    "Topic",
                    "Status"
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No progress records found for this student.")
    else:
        st.warning("No students registered yet.")

# -------------------------------
# GENERATE STUDY PLAN
# -------------------------------
elif page == "Generate Study Plan":

    st.title("Personal Study Planner")
    st.caption("Create a daily timetable based on your availability.")

    with st.form("study_plan_form"):

        subjects_input = st.text_input(
            "Subjects (separate using commas)",
            placeholder="Python, DBMS, Mathematics"
        )

        hours = st.number_input(
            "Available study hours per day",
            min_value=0.5,
            max_value=24.0,
            value=3.0,
            step=0.5
        )

        confidence = st.slider(
            "Rate your confidence level",
            1, 5, 3
        )

        submitted = st.form_submit_button("Generate My Plan")

        if submitted:

            subjects = [
                s.strip()
                for s in subjects_input.split(",")
                if s.strip()
            ]

            if not subjects:
                st.error("Please enter at least one subject.")
            else:
                total_minutes = int(hours * 60)
                breaks = 5 * max(0, total_minutes // 30 - 1)
                study_minutes = max(0, total_minutes - breaks)
                subject_minutes = study_minutes // len(subjects)

                st.success("Your study plan is ready!")

                st.metric("Daily Study Time", f"{study_minutes} minutes")

                if confidence <= 2:
                    recommendation = "Focus on basics and easy questions."
                elif confidence <= 4:
                    recommendation = "Revise concepts and solve practice questions."
                else:
                    recommendation = "Try advanced problems and mock tests."

                st.info(f"Learning recommendation: {recommendation}")

                st.subheader("Your Daily Timetable")

                for index, subject in enumerate(subjects, 1):
                    st.write(
                        f"**Session {index}: {subject} — {subject_minutes} minutes**"
                    )
                    if index < len(subjects):
                        st.caption("Take a 5-minute break.")

                st.caption("Remember to drink water and take proper rest!")

# -------------------------------
# SMART RECOMMENDATIONS
# -------------------------------
elif page == "Smart Recommendations":

    st.title("Smart Study Recommendations")
    st.caption("Identify pending topics that need attention.")

    if students:

        selected_student = st.selectbox(
            "Select Student",
            students,
            format_func=student_label
        )

        progress = view_progress(selected_student[0])

        if progress:

            pending_topics = [
                r for r in progress
                if r[4].strip().lower() != "completed"
            ]

            if pending_topics:
                st.warning(f"You have {len(pending_topics)} pending topics.")

                for record in pending_topics:
                    st.markdown(
                        f"- **{record[2]}:** {record[3]}"
                    )

                st.info("Recommendation: Focus on these pending topics first.")
            else:
                st.success("Excellent! All recorded topics are completed.")

        else:
            st.info("Add study topics to receive recommendations.")

    else:
        st.warning("Please register a student first.")

# -------------------------------
# PROGRESS ANALYTICS
# -------------------------------
elif page == "Progress Analytics":

    st.title("Progress Analytics")
    st.caption("Analyse completed and pending study topics.")

    if students:

        selected_student = st.selectbox(
            "Select Student",
            students,
            format_func=student_label
        )

        progress = view_progress(selected_student[0])

        if progress:

            total = len(progress)

            completed = sum(
                1 for r in progress
                if r[4].strip().lower() == "completed"
            )

            pending = total - completed
            percentage = completed / total * 100

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Topics", total)
            col2.metric("Completed", completed)
            col3.metric("Pending", pending)

            st.subheader("Completion Percentage")
            st.progress(percentage / 100)
            st.write(f"**{percentage:.2f}% completed**")

            chart_data = pd.DataFrame({
                "Status": ["Completed", "Pending"],
                "Topics": [completed, pending]
            })

            st.subheader("Topic Distribution")
            st.bar_chart(
                chart_data.set_index("Status"),
                color="#2563EB"
            )

        else:
            st.info("No progress records available.")

    else:
        st.warning("Please register a student first.")

# -------------------------------
# UPDATE STUDY PROGRESS
# -------------------------------
elif page == "Update Progress":

    st.title("Update Study Progress")
    st.caption("Change the completion status of a study topic.")

    if students:

        selected_student = st.selectbox(
            "Select Student",
            students,
            format_func=student_label
        )

        progress = view_progress(selected_student[0])

        if progress:

            selected_record = st.selectbox(
                "Select Topic",
                progress,
                format_func=lambda r: (
                    f"ID {r[0]} | {r[2]} - {r[3]} ({r[4]})"
                )
            )

            new_status = st.selectbox(
                "New Status",
                ["Completed", "Pending"]
            )

            if st.button("Update Status", use_container_width=True):

                if selected_record[4] == new_status:
                    st.info("The topic already has this status.")
                else:
                    result = update_progress_status(
                        selected_record[0],
                        new_status
                    )

                    if result:
                        st.success("Progress updated successfully!")
                        st.rerun()
                    else:
                        st.error("Unable to update progress.")

        else:
            st.info("No study topics available to update.")

    else:
        st.warning("Please register a student first.")
