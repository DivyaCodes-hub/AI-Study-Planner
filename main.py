
import streamlit as st
import hashlib
import secrets
import hmac

from database import (
    register_user,
    get_user_by_email,
    save_student,
    view_students,
    save_progress,
    view_progress,
    update_progress_status
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Study Planner",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# PASSWORD SECURITY
# ==========================================

def hash_password(password):
    salt = secrets.token_bytes(16)

    hashed = hashlib.scrypt(
        password.encode(),
        salt=salt,
        n=2**14,
        r=8,
        p=1
    )

    return salt.hex() + "$" + hashed.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, hash_hex = stored_hash.split("$")

        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)

        actual_hash = hashlib.scrypt(
            password.encode(),
            salt=salt,
            n=2**14,
            r=8,
            p=1
        )

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError):
        return False


# ==========================================
# SESSION MANAGEMENT
# ==========================================

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "user_email" not in st.session_state:
    st.session_state.user_email = None


# ==========================================
# REGISTRATION AND LOGIN
# ==========================================

def authentication_page():

    st.title("📚 AI Study Planner")
    st.write("Organize your studies and track your progress.")

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            email = st.text_input("Email address")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                if not email.strip() or not password:
                    st.error("Please enter email and password.")

                else:
                    try:
                        user = get_user_by_email(email)

                        if user and verify_password(
                            password,
                            user["password_hash"]
                        ):

                            st.session_state.user_id = user["id"]
                            st.session_state.user_email = user["email"]

                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error("Invalid email or password.")

                    except Exception:
                        st.error(
                            "Unable to log in right now. "
                            "Please try again later."
                        )

    with tab2:

        st.subheader("Create Your Account")

        with st.form("register_form"):

            new_email = st.text_input(
                "Email address",
                key="register_email"
            )

            new_password = st.text_input(
                "Create password",
                type="password",
                key="register_password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Register",
                use_container_width=True
            )

            if submitted:

                if not new_email.strip() or not new_password:
                    st.error("Please fill in all fields.")

                elif (
                    "@" not in new_email
                    or "." not in new_email.split("@")[-1]
                ):
                    st.error("Enter a valid email address.")

                elif len(new_password) < 8:
                    st.error(
                        "Password must contain at least 8 characters."
                    )

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    try:
                        password_hash = hash_password(new_password)

                        user_id = register_user(
                            new_email,
                            password_hash
                        )

                        if user_id:
                            st.success(
                                "Account created! Please log in."
                            )
                        else:
                            st.error(
                                "This email is already registered."
                            )

                    except Exception:
                        st.error(
                            "Unable to create your account right now. "
                            "Please try again later."
                        )


# ==========================================
# MAIN APPLICATION
# ==========================================

def main_app():

    user_id = st.session_state.user_id

    st.title("📚 AI Study Planner")

    st.sidebar.title("Navigation")

    st.sidebar.write(
        f"Logged in as: {st.session_state.user_email}"
    )

    menu = st.sidebar.selectbox(
        "Choose a feature",
        [
            "Dashboard",
            "1. Add Student",
            "2. View Students",
            "3. Add Study Progress",
            "4. View Study Progress",
            "5. Generate Study Plan",
            "6. Smart Study Recommendations",
            "7. Progress Percentage",
            "8. Update Study Progress"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.user_id = None
        st.session_state.user_email = None
        st.rerun()

    try:
        students = view_students(user_id)

    except Exception:
        st.error(
            "Unable to load your student records. "
            "Please try again."
        )
        return

    # --------------------------------------
    # DASHBOARD
    # --------------------------------------

    if menu == "Dashboard":

        st.header("Welcome to your Study Dashboard!")

        st.write(
            "Manage your students, study topics and learning progress."
        )

        st.metric("Total Students", len(students))

        st.info(
            "Choose a feature from the sidebar to get started."
        )

    # --------------------------------------
    # 1. ADD STUDENT
    # --------------------------------------

    elif menu == "1. Add Student":

        st.header("Add Student Details")

        with st.form("add_student_form"):

            name = st.text_input("Student Name")
            course = st.text_input("Course")

            submitted = st.form_submit_button("Save Student")

            if submitted:

                if name.strip() and course.strip():

                    save_student(
                        user_id,
                        name.strip(),
                        course.strip()
                    )

                    st.success("Student added successfully!")

                else:
                    st.error(
                        "Please enter both name and course."
                    )

    # --------------------------------------
    # 2. VIEW STUDENTS
    # --------------------------------------

    elif menu == "2. View Students":

        st.header("Student Details")

        if students:

            st.dataframe(
                students,
                use_container_width=True
            )

        else:
            st.info("No student records found.")

    # --------------------------------------
    # 3. ADD STUDY PROGRESS
    # --------------------------------------

    elif menu == "3. Add Study Progress":

        st.header("Add Study Progress")

        if not students:
            st.info("Please add a student first.")

        else:

            student = st.selectbox(
                "Select Student",
                students,
                format_func=lambda x: (
                    f'{x["name"]} (ID: {x["id"]})'
                )
            )

            with st.form("add_progress_form"):

                subject = st.text_input("Subject")
                topic = st.text_input("Topic")

                status = st.selectbox(
                    "Status",
                    ["Pending", "Completed"]
                )

                submitted = st.form_submit_button("Save Progress")

                if submitted:

                    if subject.strip() and topic.strip():

                        saved = save_progress(
                            user_id,
                            student["id"],
                            subject.strip(),
                            topic.strip(),
                            status
                        )

                        if saved:
                            st.success("Study progress saved!")
                        else:
                            st.error("Unable to save progress.")

                    else:
                        st.error("Enter subject and topic.")

    # --------------------------------------
    # 4. VIEW STUDY PROGRESS
    # --------------------------------------

    elif menu == "4. View Study Progress":

        st.header("View Study Progress")

        if not students:
            st.info("No students available.")

        else:

            student = st.selectbox(
                "Select Student",
                students,
                format_func=lambda x: (
                    f'{x["name"]} (ID: {x["id"]})'
                )
            )

            progress = view_progress(
                user_id,
                student["id"]
            )

            if progress:

                st.dataframe(
                    progress,
                    use_container_width=True
                )

            else:
                st.info("No progress records found.")

    # --------------------------------------
    # 5. GENERATE STUDY PLAN
    # --------------------------------------

    elif menu == "5. Generate Study Plan":

        st.header("Generate Your Study Plan")

        subjects_input = st.text_input(
            "Enter subjects separated by commas"
        )

        hours = st.number_input(
            "Daily study hours",
            min_value=0.5,
            max_value=24.0,
            value=2.0
        )

        confidence = st.slider(
            "Rate your confidence",
            1,
            5,
            3
        )

        if st.button("Generate Plan"):

            subjects = [
                subject.strip()
                for subject in subjects_input.split(",")
                if subject.strip()
            ]

            if not subjects:
                st.error("Enter at least one subject.")

            else:

                available_minutes = int(hours * 60)

                break_minutes = (
                    5 * max(0, available_minutes // 30 - 1)
                )

                study_minutes = max(
                    0,
                    available_minutes - break_minutes
                )

                subject_minutes = (
                    study_minutes // len(subjects)
                )

                st.subheader("Your Personal Study Plan")

                for subject in subjects:

                    st.write(f"**Subject: {subject}**")

                    st.write(
                        f"Suggested time: {subject_minutes} minutes"
                    )

                    if confidence <= 2:

                        st.write(
                            "Recommendation: Focus on basics and easy questions."
                        )

                    elif confidence <= 4:

                        st.write(
                            "Recommendation: Revise concepts and practise questions."
                        )

                    else:

                        st.write(
                            "Recommendation: Try advanced problems and mock tests."
                        )

                st.success("Your study plan is ready!")

    # --------------------------------------
    # 6. SMART STUDY RECOMMENDATIONS
    # --------------------------------------

    elif menu == "6. Smart Study Recommendations":

        st.header("Smart Study Recommendations")

        if not students:
            st.info("Please add a student first.")

        else:

            student = st.selectbox(
                "Select Student",
                students,
                format_func=lambda x: (
                    f'{x["name"]} (ID: {x["id"]})'
                )
            )

            progress = view_progress(
                user_id,
                student["id"]
            )

            pending_topics = [
                record for record in progress
                if record["status"].strip().lower() != "completed"
            ]

            if pending_topics:

                st.subheader("Recommended Topics")

                for record in pending_topics:

                    st.write(
                        f'- {record["subject"]}: {record["topic"]}'
                    )

                st.info(
                    "Focus on these pending topics first."
                )

            else:

                st.success(
                    "Excellent! All recorded topics are completed."
                    if progress else
                    "Add study topics to receive recommendations."
                )

    # --------------------------------------
    # 7. PROGRESS PERCENTAGE
    # --------------------------------------

    elif menu == "7. Progress Percentage":

        st.header("Study Progress Report")

        if not students:
            st.info("No students available.")

        else:

            student = st.selectbox(
                "Select Student",
                students,
                format_func=lambda x: (
                    f'{x["name"]} (ID: {x["id"]})'
                )
            )

            progress = view_progress(
                user_id,
                student["id"]
            )

            if progress:

                total = len(progress)

                completed = sum(
                    1 for record in progress
                    if record["status"].strip().lower() == "completed"
                )

                pending = total - completed

                percentage = completed / total * 100

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Topics", total)
                col2.metric("Completed", completed)
                col3.metric("Pending", pending)

                st.subheader("Completion Percentage")

                st.progress(int(percentage))

                st.write(
                    f"**{percentage:.2f}% completed**"
                )

            else:
                st.info("No study progress found.")

    # --------------------------------------
    # 8. UPDATE STUDY PROGRESS
    # --------------------------------------

    elif menu == "8. Update Study Progress":

        st.header("Update Study Progress")

        if not students:
            st.info("No students available.")

        else:

            student = st.selectbox(
                "Select Student",
                students,
                format_func=lambda x: (
                    f'{x["name"]} (ID: {x["id"]})'
                )
            )

            progress = view_progress(
                user_id,
                student["id"]
            )

            if progress:

                record = st.selectbox(
                    "Select Topic",
                    progress,
                    format_func=lambda x: (
                        f'{x["topic"]} - {x["status"]} (ID: {x["id"]})'
                    )
                )

                new_status = st.selectbox(
                    "New Status",
                    ["Pending", "Completed"]
                )

                if st.button("Update Progress"):

                    result = update_progress_status(
                        user_id,
                        record["id"],
                        new_status
                    )

                    if result:
                        st.success(
                            "Progress updated successfully!"
                        )
                        st.rerun()

                    else:
                        st.error("Unable to update progress.")

            else:
                st.info("No progress records found.")


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if st.session_state.user_id is None:
    authentication_page()

else:
    main_app()
