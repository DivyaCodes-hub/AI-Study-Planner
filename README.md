# AI Study Planner

## Project Overview

AI Study Planner is a Python-based mini project designed to help students organize their study schedules and track their learning progress.

The application uses Python and SQLite to store student details, manage study topics, generate study plans, and calculate study completion percentages.

## Features

1. **Add Student** – Save student name and course details.
2. **View Students** – Display registered student records.
3. **Add Study Progress** – Record subjects, topics, and completion status.
4. **View Study Progress** – View recorded study topics.
5. **Generate Study Plan** – Create a daily study timetable based on available study hours and confidence level.
6. **Smart Study Recommendations** – Identify pending topics for further study.
7. **Progress Percentage** – Calculate completed and pending topics and overall completion percentage.
8. **Update Study Progress** – Change a topic's status between Completed and Pending.
9. **Exit** – Close the application.

## Technologies Used

- Python
- SQLite Database
- PyCharm IDE

## Project Structure

```text
AI Study Planner/
│
├── main.py
├── database.py
├── study_planner.db
├── README.md
└── Backup/
```

## Database

The project uses SQLite to store information.

It contains two main tables:

- **students** – Stores student ID, name, and course.
- **progress** – Stores student ID, subject, topic, and completion status.

## How to Run the Project

1. Install Python.
2. Open the project folder in PyCharm.
3. Open `main.py`.
4. Run the program.
5. Select an option from the displayed menu.
6. Follow the instructions in the console.

## Python Concepts Used

- Functions
- Conditional statements
- Loops
- Lists and tuples
- User input and output
- Exception handling
- Modules and imports
- SQLite database connectivity
- SQL queries (INSERT, SELECT, UPDATE)

## Learning Outcomes

Through this project, I gained practical experience in Python programming, database management, modular programming, and building a menu-driven application.

## Future Enhancements

- Develop a graphical user interface.
- Add user login and authentication.
- Integrate an actual AI/ML-based recommendation system.
- Add reminders and notifications.
- Include visual progress charts.

## Author

Developed as a Python mini project to improve programming and database management skills.