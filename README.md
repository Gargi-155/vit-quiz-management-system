VIT Bhopal – Quiz Management System
Author: Gargi

A modern, fully responsive, full-stack quiz management system built for teachers and students of VIT Bhopal.
Teachers can create quizzes, publish them, monitor submissions, download CSV reports, and view anti-cheat flags.
Students can take quizzes easily with a clean and minimal interface.

This project uses:

Frontend: HTML, CSS, JavaScript

Backend: Python (Flask)

Database: SQLite

Security: Sessions, Access Control

Anti-cheat detection: Tab-switch / focus-loss tracking

Features
For Teachers
    Create quizzes with unlimited questions
    Add up to 4 options per question
    Select correct answers using UI (no JSON needed)
    Save drafts locally in browser
    Publish & unpublish quizzes
    View all past quizzes created
    View all student submissions
    Download result CSV
    Email CSV directly
    See anti-cheat flags (tab switching, window blur events, etc.)
    Clean, modern glass UI

For Students
    View active quizzes assigned by their teacher
    Simple and intuitive UI
    Submit responses securely
    Automatic scoring
    Anti-cheat detection runs silently in background

Tech Stack
    Layer	Technology
        Frontend	HTML, CSS, JavaScript
    Backend	
        Flask (Python)
    Database	
        SQLite
    Authentication	Sessions + password hashing
    Styling	Custom CSS (Glass UI theme)


Project Structure
HRM/
│
├── backend/
│   ├── app.py                 # Flask server
│   ├── models.py              # SQLAlchemy models
│   ├── db_create.py           # Creates database & sample users
│   ├── instance/
│   │   ├── quiz.db            # SQLite database
│   │   └── quiz.db.bak        # Backup DB
│   ├── requirements.txt
│   └── add_flags_column.py    # DB migration for anti-cheat
│
├── frontend/
│   ├── index.html             # Login page
│   ├── student.html           # Student dashboard
│   ├── teacher_dashboard.html # Create/manage quizzes
│   ├── teacher_results.html   # View results + flags
│   ├── quiz_take.html         # Quiz taking UI
│   └── static/
│       ├── css/styles.css     # Global styles
│       └── js/main.js         # Shared JS
│
└── README.md                  # Project documentation 


AUTHOR - GARGI
