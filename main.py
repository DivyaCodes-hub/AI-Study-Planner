
from database import (
    create_tables,
    save_student,
    view_students,
    save_progress,
    view_progress,
    update_progress_status
)


# ==================================
# AI STUDY PLANNER
# ==================================


# 1. Add Student
def add_student():
    print("\n--- Add Student Details ---")

    name = input("Enter student name: ").strip()
    course = input("Enter course: ").strip()

    if not name or not course:
        print("Name and course cannot be empty!")
        return

    save_student(name, course)
    print("Student details saved successfully!")


# 2. View Students
def display_students():
    print("\n--- Student Details ---")

    students = view_students()

    if not students:
        print("No student records found.")
        return

    for student in students:
        print(student)


# 3. Add Study Progress
def add_progress():
    print("\n--- Add Study Progress ---")

    students = view_students()

    if not students:
        print("Please add a student first.")
        return

    for student in students:
        print(student)

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Enter a valid student ID.")
        return

    if not any(student[0] == student_id for student in students):
        print("Student ID not found.")
        return

    subject = input("Enter subject: ").strip()
    topic = input("Enter topic: ").strip()
    status = input("Enter status (Completed/Pending): ").strip()

    if not subject or not topic:
        print("Subject and topic cannot be empty!")
        return

    if status.lower() not in ("completed", "pending"):
        print("Status must be Completed or Pending.")
        return

    save_progress(
        student_id,
        subject,
        topic,
        status.capitalize()
    )

    print("Study progress saved successfully!")


# 4. View Study Progress
def display_progress():
    print("\n--- View Study Progress ---")

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Enter a valid student ID.")
        return

    progress = view_progress(student_id)

    if not progress:
        print("No progress records found.")
        return

    print("\nID | Subject | Topic | Status")

    for record in progress:
        print(record)


# 5. Generate Study Plan
def generate_study_plan():
    print("\n--- Generate Study Plan ---")

    subjects = input(
        "Enter your subjects separated by commas: "
    ).split(",")

    subjects = [
        subject.strip()
        for subject in subjects
        if subject.strip()
    ]

    if not subjects:
        print("Please enter at least one subject.")
        return

    try:
        hours = float(input("How many hours can you study daily? "))
        confidence = int(input("Rate your confidence (1-5): "))
    except ValueError:
        print("Please enter valid numbers.")
        return

    if hours <= 0 or not 1 <= confidence <= 5:
        print("Enter positive study hours and confidence from 1 to 5.")
        return

    print("\n===== YOUR PERSONAL STUDY PLAN =====")

    available_minutes = int(hours * 60)
    break_minutes = 5 * max(0, available_minutes // 30 - 1)
    study_minutes = max(0, available_minutes - break_minutes)

    subject_minutes = study_minutes // len(subjects)

    for subject in subjects:
        print(f"\nSubject: {subject}")
        print(f"Suggested study time: {subject_minutes} minutes")

        if confidence <= 2:
            print("Recommendation: Focus on basics and easy questions.")
        elif confidence <= 4:
            print("Recommendation: Revise concepts and solve practice questions.")
        else:
            print("Recommendation: Try advanced problems and mock tests.")

    print("\n--- Daily Timetable ---")

    for index, subject in enumerate(subjects, start=1):
        print(
            f"Session {index}: Study {subject} "
            f"for {subject_minutes} minutes"
        )

        if index < len(subjects):
            print("Take a 5-minute break.")

    print("\nRemember to drink water and take proper rest!")


# 6. Smart Study Recommendations
def recommend_next_topics():
    print("\n--- Smart Study Recommendations ---")

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Please enter a valid student ID.")
        return

    students = view_students()

    if not any(student[0] == student_id for student in students):
        print("Student ID not found.")
        return

    progress = view_progress(student_id)

    if not progress:
        print("No study progress found. Add your topics first.")
        return

    pending_topics = []

    for record in progress:
        subject = record[2]
        topic = record[3]
        status = record[4]

        if status.strip().lower() != "completed":
            pending_topics.append((subject, topic))

    if pending_topics:
        print("\nRecommended topics to study next:")

        for subject, topic in pending_topics:
            print(f"- {subject}: {topic}")

        print("\nRecommendation: Focus on these pending topics first.")

    else:
        print("\nExcellent! All recorded topics are completed.")


# 7. Study Progress Percentage
def show_progress_percentage():
    print("\n--- Study Progress Report ---")

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Please enter a valid student ID.")
        return

    students = view_students()

    if not any(student[0] == student_id for student in students):
        print("Student ID not found.")
        return

    progress = view_progress(student_id)

    if not progress:
        print("No study progress found.")
        return

    total = len(progress)

    completed = sum(
        1 for record in progress
        if record[4].strip().lower() == "completed"
    )

    pending = total - completed
    percentage = (completed / total) * 100

    print("\n===== YOUR PROGRESS REPORT =====")
    print("Total Topics:", total)
    print("Completed Topics:", completed)
    print("Pending Topics:", pending)
    print(f"Completion Percentage: {percentage:.2f}%")


# 8. Update Study Progress
def update_student_progress():
    print("\n--- Update Study Progress ---")

    students = view_students()

    if not students:
        print("No student records found.")
        return

    for student in students:
        print(student)

    try:
        student_id = int(input("Enter student ID: "))
    except ValueError:
        print("Enter a valid student ID.")
        return

    if not any(student[0] == student_id for student in students):
        print("Student ID not found.")
        return

    progress = view_progress(student_id)

    if not progress:
        print("No study progress found.")
        return

    print("\nYour study topics:")

    for record in progress:
        print(record)

    try:
        progress_id = int(input("Enter progress ID to update: "))
    except ValueError:
        print("Enter a valid progress ID.")
        return

    if not any(record[0] == progress_id for record in progress):
        print("Progress ID not found for this student.")
        return

    new_status = input(
        "Enter new status (Completed/Pending): "
    ).strip()

    if new_status.lower() not in ("completed", "pending"):
        print("Status must be Completed or Pending.")
        return

    result = update_progress_status(
        progress_id,
        new_status.capitalize()
    )

    if result:
        print("Study progress updated successfully!")
    else:
        print("Unable to update study progress.")


# ==================================
# MAIN MENU
# ==================================

def main():
    create_tables()

    while True:
        print("\n========== AI STUDY PLANNER ==========")
        print("1. Add Student")
        print("2. View Students")
        print("3. Add Study Progress")
        print("4. View Study Progress")
        print("5. Generate Study Plan")
        print("6. Get Smart Study Recommendations")
        print("7. View Study Progress Percentage")
        print("8. Update Study Progress")
        print("9. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_student()

        elif choice == "2":
            display_students()

        elif choice == "3":
            add_progress()

        elif choice == "4":
            display_progress()

        elif choice == "5":
            generate_study_plan()

        elif choice == "6":
            recommend_next_topics()

        elif choice == "7":
            show_progress_percentage()

        elif choice == "8":
            update_student_progress()

        elif choice == "9":
            print("Thank you for using AI Study Planner!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
