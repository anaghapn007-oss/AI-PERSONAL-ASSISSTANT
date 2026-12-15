import json
from datetime import date, datetime, timedelta
from pathlib import Path

from database import db_session, init_db


def _iso_date(offset_days: int = 0) -> str:
    return (date.today() + timedelta(days=offset_days)).isoformat()


def _week_day(weekday_index: int) -> str:
    """Return YYYY-MM-DD for Mon (0) .. Fri (4) of the current week."""
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return (monday + timedelta(days=weekday_index)).isoformat()


def _iso_dt(offset_days: int = 0, hour: int = 9, minute: int = 0) -> str:
    base = datetime.combine(date.today() + timedelta(days=offset_days), datetime.min.time())
    return base.replace(hour=hour, minute=minute).isoformat(timespec="minutes")


def seed_demo_data(db_path: Path | None = None, force: bool = False) -> bool:
    """Populate SQLite with Naveen Kumar's personal student data and Mon-Fri timetable.

    Returns True if data was seeded, False if existing data was preserved.
    """
    if force:
        with db_session(db_path) as conn:
            for table in (
                "chat_messages",
                "notes",
                "emails",
                "calendar_events",
                "tasks",
                "contacts",
                "user_profile",
            ):
                conn.execute(f"DROP TABLE IF EXISTS {table}")

    init_db(db_path)

    with db_session(db_path) as conn:
        existing = conn.execute("SELECT COUNT(*) FROM user_profile").fetchone()[0]
        if existing > 0 and not force:
            return False

        now_iso = datetime.now().isoformat(timespec="seconds")

        goals = [
            "Finish Final Year AIML Project with working prototype & clean documentation",
            "Prepare for Campus Placements (Python DSA, Aptitude, SQL & Mock Interviews)",
            "Score high in 4th Semester subjects (Stats, Python DS, R, EDA, IoT)",
            "Complete Real Time Mini Project weekly milestones on time",
        ]

        preferences = {
            "college": "Excel Polytechnic College, Coimbatore",
            "year_semester": "2nd Year · 4th Semester",
            "daily_routine": "College classes 09:00 AM - 04:20 PM (Mon-Fri); evening self-study & placement prep",
            "breaks": "Morning break 10:40-10:55 AM, Lunch 12:35-01:20 PM, Afternoon break 03:00-03:10 PM",
            "tone": "Casual and friendly, encouraging, easy-to-scan bullet points",
            "family_priority": "Stay connected with family and keep weekends free for family time",
        }

        conn.execute(
            """
            INSERT INTO user_profile (
                id, full_name, role, company, location, timezone,
                work_hours, focus_block, communication_style,
                goals_json, preferences_json, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                1,
                "Naveen Kumar",
                "2nd Year Student (4th Sem)",
                "Excel Polytechnic College",
                "Coimbatore, Tamil Nadu, India",
                "Asia/Kolkata (IST, UTC+05:30)",
                "09:00 - 16:20 (College) + Evening Study",
                "18:30 - 20:30 (Placement Prep & AIML Project Study)",
                "Casual, friendly, supportive, clear step-by-step bullet points",
                json.dumps(goals),
                json.dumps(preferences),
                now_iso,
            ),
        )

        contacts = [
            (
                "Appa (Father)",
                "Family",
                "Home",
                "appa.family@example.com",
                "",
                "Family",
                "Check in over call in the evening; ask about weekend visit & college fee receipt.",
            ),
            (
                "Amma (Mother)",
                "Family",
                "Home",
                "amma.family@example.com",
                "",
                "Family",
                "Remind her about Saturday plans and favorite home-cooked lunch.",
            ),
            (
                "Sister / Sibling",
                "Family",
                "Home",
                "family.home@example.com",
                "",
                "Family",
                "Keep in touch on weekend plans and family updates.",
            ),
            (
                "Prof. Karthik Raj",
                "Mini Project & AIML Guide",
                "Excel Polytechnic College, Coimbatore",
                "karthik.raj@excelpolytechnic.edu.in",
                "",
                "Faculty / Project Guide",
                "Reviews Real Time Mini Project weekly demo and guides Final Year AIML Project topics.",
            ),
            (
                "Placement Cell Coordinator",
                "Training & Placement Officer",
                "Excel Polytechnic College, Coimbatore",
                "placements@excelpolytechnic.edu.in",
                "",
                "College Placement Cell",
                "Shares aptitude mock test links, Python coding drives, and resume submission dates.",
            ),
            (
                "Arjun S.",
                "4th Sem Classmate & Project Teammate",
                "Excel Polytechnic College, Coimbatore",
                "arjun.4sem@student.excelpoly.in",
                "",
                "Teammate / Friend",
                "Partner for Real Time Mini Project and Embedded Systems & IoT lab.",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO contacts (name, role, organization, email, phone, relationship, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            contacts,
        )

        tasks = [
            (
                "Solve 5 Probability & Statistics practice problems",
                "Cover conditional probability, Bayes theorem, and normal distribution exercises for 4th sem.",
                _iso_date(0),
                "18:00",
                "high",
                "in_progress",
                "study",
                _iso_dt(0, 8, 30),
            ),
            (
                "Complete Data Structures using Python stack/queue lab code",
                "Test linked list, stack, and queue programs in Python before next lab review.",
                _iso_date(0),
                "19:30",
                "urgent",
                "pending",
                "study",
                _iso_dt(0, 9, 15),
            ),
            (
                "Placement Prep: Solve 3 Python DSA problems + 20 aptitude Qs",
                "Practice arrays, strings, and time/percentages for upcoming campus placement mock test.",
                _iso_date(0),
                "20:30",
                "high",
                "pending",
                "study",
                _iso_dt(0, 10, 0),
            ),
            (
                "Prepare Real Time Mini Project weekly progress demo",
                "Sync with Arjun on IoT sensor data pipeline + Python dashboard for Prof. Karthik Raj.",
                _iso_date(0),
                "16:00",
                "urgent",
                "pending",
                "study",
                _iso_dt(-1, 17, 0),
            ),
            (
                "Call Appa & Amma tonight after study block",
                "Share college update and confirm weekend family plan.",
                _iso_date(0),
                "21:15",
                "medium",
                "pending",
                "personal",
                _iso_dt(0, 12, 0),
            ),
            (
                "Practice R Programming data frames & ggplot2 script",
                "Finish R vectors, factors, and summary statistics worksheet.",
                _iso_date(1),
                "18:30",
                "medium",
                "pending",
                "study",
                _iso_dt(-1, 14, 0),
            ),
            (
                "Create Data Exploration & Visualization charts in Python",
                "Plot correlation heatmap, boxplots, and histograms using pandas & matplotlib.",
                _iso_date(1),
                "20:00",
                "high",
                "pending",
                "study",
                _iso_dt(-1, 16, 0),
            ),
            (
                "Check Embedded Systems & IoT circuit diagram & sensor pins",
                "Verify DHT11/ultrasonic pinout and microcontroller code before lab session.",
                _iso_date(2),
                "10:30",
                "medium",
                "pending",
                "study",
                _iso_dt(-1, 19, 0),
            ),
            (
                "Shortlist 3 Final Year AIML Project problem statements",
                "Compare predictive maintenance, smart campus IoT + ML, and student assistant ideas.",
                _iso_date(3),
                "19:00",
                "high",
                "pending",
                "study",
                _iso_dt(-2, 18, 0),
            ),
            (
                "Organized 4th semester notes & Python notebook folder",
                "Created clean folders for all 6 subjects.",
                _iso_date(-1),
                "20:00",
                "low",
                "done",
                "study",
                _iso_dt(-2, 15, 0),
            ),
        ]
        conn.executemany(
            """
            INSERT INTO tasks (title, description, due_date, due_time, priority, status, category, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            tasks,
        )

        # Monday (0) to Friday (4) Timetable: 09:00 AM to 04:20 PM (16:20)
        timetable = [
            # MONDAY (0)
            (0, "09:00", "09:50", "Probability and Statistics", "Room 204", "Subject Faculty", "class", "Random variables & probability distributions"),
            (0, "09:50", "10:40", "Data Structures using Python", "Room 204", "Subject Faculty", "class", "Arrays, linked lists & recursion in Python"),
            (0, "10:55", "12:35", "Data Structures using Python Lab", "CS Lab 1", "Lab Instructor", "lab", "Hands-on coding: Stacks & Queues in Python"),
            (0, "13:20", "14:10", "R Programming", "Room 204", "Subject Faculty", "class", "Vectors, lists, matrices & data frames"),
            (0, "14:10", "15:00", "Data Exploration and Visualization", "Room 204", "Subject Faculty", "class", "EDA workflow, missing values & outlier checks"),
            (0, "15:10", "16:20", "Embedded Systems and IoT", "IoT Block B", "Subject Faculty", "class", "Microcontroller architecture & sensor interfacing"),

            # TUESDAY (1)
            (1, "09:00", "09:50", "Embedded Systems and IoT", "IoT Block B", "Subject Faculty", "class", "Communication protocols: UART, I2C, SPI"),
            (1, "09:50", "10:40", "Probability and Statistics", "Room 204", "Subject Faculty", "class", "Binomial, Poisson & Normal distributions"),
            (1, "10:55", "12:35", "R Programming Lab", "Analytics Lab", "Lab Instructor", "lab", "Data cleaning & plotting with ggplot2 in R"),
            (1, "13:20", "14:10", "Data Structures using Python", "Room 204", "Subject Faculty", "class", "Trees, binary search & sorting algorithms"),
            (1, "14:10", "15:00", "Data Exploration and Visualization", "Room 204", "Subject Faculty", "class", "Visual storytelling with bar, scatter & heatmaps"),
            (1, "15:10", "16:20", "Real Time Mini Project", "Project Lab", "Prof. Karthik Raj, Arjun S.", "project", "Weekly build sprint & architecture review"),

            # WEDNESDAY (2)
            (2, "09:00", "09:50", "Data Exploration and Visualization", "Room 204", "Subject Faculty", "class", "Feature distributions & multivariate plots"),
            (2, "09:50", "10:40", "R Programming", "Room 204", "Subject Faculty", "class", "Functions, apply family & CSV import/export"),
            (2, "10:55", "12:35", "Embedded Systems and IoT Lab", "IoT Lab", "Lab Instructor, Arjun S.", "lab", "Sensor wiring, serial monitor & telemetry logging"),
            (2, "13:20", "14:10", "Probability and Statistics", "Room 204", "Subject Faculty", "class", "Sampling theory & hypothesis testing basics"),
            (2, "14:10", "15:00", "Data Structures using Python", "Room 204", "Subject Faculty", "class", "Hashing, dictionaries & graph traversals"),
            (2, "15:10", "16:20", "Real Time Mini Project", "Project Lab", "Prof. Karthik Raj, Arjun S.", "project", "Connect backend data & test live sensors"),

            # THURSDAY (3)
            (3, "09:00", "09:50", "R Programming", "Room 204", "Subject Faculty", "class", "Statistical tests & regression models in R"),
            (3, "09:50", "10:40", "Probability and Statistics", "Room 204", "Subject Faculty", "class", "Correlation, covariance & linear regression"),
            (3, "10:55", "12:35", "Data Exploration and Visualization Lab", "CS Lab 2", "Lab Instructor", "lab", "Pandas EDA & Seaborn visualization notebook"),
            (3, "13:20", "14:10", "Embedded Systems and IoT", "IoT Block B", "Subject Faculty", "class", "MQTT, cloud telemetry & edge computing basics"),
            (3, "14:10", "15:00", "Data Structures using Python", "Room 204", "Subject Faculty", "class", "BFS, DFS & algorithm complexity practice"),
            (3, "15:10", "16:20", "Real Time Mini Project", "Project Lab", "Prof. Karthik Raj, Arjun S.", "project", "Debug integration & prepare demo checklist"),

            # FRIDAY (4)
            (4, "09:00", "09:50", "Data Structures using Python", "Room 204", "Subject Faculty", "class", "Weekly coding problem-solving & viva prep"),
            (4, "09:50", "10:40", "Embedded Systems and IoT", "IoT Block B", "Subject Faculty", "class", "Smart IoT case studies & mini-project tips"),
            (4, "10:55", "11:45", "Probability and Statistics", "Room 204", "Subject Faculty", "class", "Solved numericals & internal test revision"),
            (4, "11:45", "12:35", "R Programming", "Room 204", "Subject Faculty", "class", "Mini case study using R Markdown"),
            (4, "13:20", "14:10", "Data Exploration and Visualization", "Room 204", "Subject Faculty", "class", "Dashboard design principles & KPI selection"),
            (4, "14:10", "16:20", "Real Time Mini Project & Placement Prep", "Project Lab / Seminar Hall", "Prof. Karthik Raj, Placement Cell", "project", "Project status demo + Friday aptitude/Python test"),
        ]

        events = [
            (
                title,
                _week_day(day_idx),
                start_t,
                end_t,
                loc,
                attendees,
                ev_type,
                notes_txt,
            )
            for (day_idx, start_t, end_t, title, loc, attendees, ev_type, notes_txt) in timetable
        ]

        # Add Naveen's evening study & family blocks for today
        events.append(
            (
                "Evening Focus: Placement Prep (Python DSA & Aptitude)",
                _iso_date(0),
                "18:30",
                "19:45",
                "Home Study Desk",
                "Naveen Kumar",
                "study",
                "Daily 45m Python coding + 30m quantitative aptitude practice.",
            )
        )
        events.append(
            (
                "Final Year AIML Project Brainstorming & Family Call",
                _iso_date(0),
                "20:30",
                "21:30",
                "Home",
                "Naveen Kumar, Family",
                "personal",
                "Review 3 AIML project ideas, then call Appa & Amma.",
            )
        )

        conn.executemany(
            """
            INSERT INTO calendar_events (title, event_date, start_time, end_time, location, attendees, event_type, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            events,
        )

        emails = [
            (
                "Prof. Karthik Raj",
                "karthik.raj@excelpolytechnic.edu.in",
                "[Action Needed] Real Time Mini Project — Weekly Demo Check",
                "Please bring your working prototype module and problem statement sheet during this week's project hour.",
                (
                    "Hi Naveen,\n\n"
                    "During our Real Time Mini Project lab session (3:10 PM - 4:20 PM), please be ready to show:\n"
                    "1. Current data flow or hardware/sensor module working status.\n"
                    "2. Updated division of tasks between you and Arjun.\n"
                    "3. Any blockers you need help with before the internal review.\n\n"
                    "Also, start shortlisting ideas for your Final Year AIML Project so we can discuss them next week.\n\n"
                    "Best regards,\nProf. Karthik Raj\nExcel Polytechnic College, Coimbatore"
                ),
                _iso_dt(0, 8, 30),
                "work",
                "urgent",
                1,
                "",
            ),
            (
                "Excel Polytechnic Placement Cell",
                "placements@excelpolytechnic.edu.in",
                "Placement Prep Drive: Python DSA & Aptitude Mock Test This Friday",
                "Mandatory practice assessment for 2nd & final-year students focusing on Python, SQL, and aptitude.",
                (
                    "Dear Students,\n\n"
                    "Our Training & Placement Cell is conducting a diagnostic mock test this Friday afternoon:\n"
                    "- Section A: Quantitative Aptitude & Logical Reasoning (25 mins)\n"
                    "- Section B: Python Data Structures & Problem Solving (35 mins)\n\n"
                    "Tip: Revise arrays, strings, dictionaries, and basic SQL queries before Friday!\n\n"
                    "Regards,\nPlacement Cell, Excel Polytechnic College"
                ),
                _iso_dt(0, 9, 45),
                "work",
                "high",
                1,
                "",
            ),
            (
                "Arjun S.",
                "arjun.4sem@student.excelpoly.in",
                "Mini Project: IoT sensor CSV & Python script uploaded",
                "Hey Naveen, I pushed the sample sensor logs and circuit pinout notes. Can you test the Python visualizer?",
                (
                    "Hey Naveen!\n\n"
                    "I finished wiring the Embedded Systems & IoT sensor test and exported sample readings to CSV. "
                    "Could you run our Python Data Exploration & Visualization script on it before the 3:10 PM project slot?\n\n"
                    "Let me know if any column names need tweaking!\n- Arjun"
                ),
                _iso_dt(0, 11, 10),
                "work",
                "high",
                1,
                "",
            ),
            (
                "Appa (Family)",
                "appa.family@example.com",
                "Weekend home plan & how are your 4th sem classes going?",
                "Call us tonight after your study time. Amma wanted to check if you're coming home this weekend.",
                (
                    "Hi Naveen,\n\n"
                    "Hope your 4th semester classes at Excel Polytechnic are going well! "
                    "Call me and Amma tonight around 9 PM after finishing your study work. "
                    "Let us know your weekend schedule.\n\n"
                    "Love,\nAppa"
                ),
                _iso_dt(0, 12, 15),
                "personal",
                "medium",
                1,
                "",
            ),
            (
                "CS & Analytics Lab Dept",
                "cslab@excelpolytechnic.edu.in",
                "Reminder: Data Structures in Python & R Lab Observation Sign-off",
                "Keep your executed lab programs and outputs updated in your observation notebook.",
                (
                    "Dear 4th Semester Students,\n\n"
                    "Please ensure all completed programs for Data Structures using Python and R Programming "
                    "are documented with sample outputs in your lab record before next week's check."
                ),
                _iso_dt(-1, 16, 40),
                "work",
                "medium",
                0,
                "",
            ),
            (
                "AIML Student Digest",
                "digest@aimlstudent.io",
                "Top 5 Final Year AIML & IoT Project Ideas for 2026 Placements",
                "Why combining Embedded IoT telemetry with Python ML anomaly detection stands out in interviews.",
                (
                    "Highlights this week:\n"
                    "1. Smart Predictive Maintenance using IoT sensors + Python Scikit-Learn.\n"
                    "2. Student Study & Productivity AI Assistant using Gemini API + SQLite.\n"
                    "3. Exploratory Data Analysis dashboards that explain business/real-world impact."
                ),
                _iso_dt(-1, 7, 30),
                "newsletter",
                "low",
                1,
                "",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO emails (
                sender_name, sender_email, subject, snippet, body,
                received_at, category, priority, is_unread, draft_reply
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            emails,
        )

        notes = [
            (
                "College & 4th Semester Overview",
                (
                    "Name: Naveen Kumar\n"
                    "College: Excel Polytechnic College, Coimbatore\n"
                    "Year / Sem: 2nd Year, 4th Semester\n"
                    "Timetable: Monday - Friday, 09:00 AM to 04:20 PM\n"
                    "Subjects:\n"
                    "1. Probability and Statistics\n"
                    "2. Data Structures using Python\n"
                    "3. R Programming\n"
                    "4. Data Exploration and Visualization\n"
                    "5. Embedded Systems and IoT\n"
                    "6. Real Time Mini Project"
                ),
                "college,coimbatore,4th-sem,timetable",
                _iso_dt(0, 8, 0),
            ),
            (
                "Final Year AIML Project Ideas",
                (
                    "Goal: Build an impressive, interview-ready Final Year AIML Project.\n"
                    "Shortlisted directions:\n"
                    "1. AI Personal Assistant for Students (Python + Gemini API + SQLite + React)\n"
                    "2. Smart IoT Environmental Anomaly Detector (Embedded IoT + Python ML + Visualization)\n"
                    "3. Student Placement Readiness & Resume Analyzer using NLP"
                ),
                "aiml,final-year-project,ideas",
                _iso_dt(0, 10, 0),
            ),
            (
                "Placement Preparation Checklist",
                (
                    "Target: Ready for campus placements.\n"
                    "Daily Habit (18:30 - 19:45):\n"
                    "- Python DSA: Arrays, Strings, Stacks, Queues, Trees, Hashmaps\n"
                    "- Aptitude: Percentages, Ratios, Time & Work, Probability\n"
                    "- Core Subjects: Probability & Statistics, R/EDA basics, SQL joins\n"
                    "- GitHub: Keep Real Time Mini Project & AIML repo clean with README"
                ),
                "placement,dsa,python,aptitude",
                _iso_dt(-1, 20, 0),
            ),
            (
                "Family Reminders",
                (
                    "Call Appa & Amma regularly after evening study.\n"
                    "Confirm weekend travel / family dinner plans."
                ),
                "family,personal",
                _iso_dt(-1, 21, 0),
            ),
        ]
        conn.executemany(
            """
            INSERT INTO notes (title, content, tags, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            notes,
        )

        welcome_msg = (
            "Hey Naveen! Good to see you! I've loaded your **2nd Year, 4th Semester** setup for "
            "**Excel Polytechnic College, Coimbatore** — including your full **Monday–Friday (9:00 AM – 4:20 PM)** "
            "timetable across all 6 subjects, your study & placement prep tasks, family contacts, and custom inbox.\n\n"
            "Try asking me:\n"
            "- *\"Hey Ava, what classes and tasks do I have today?\"*\n"
            "- *\"Show my full Monday to Friday timetable\"*\n"
            "- *\"Help me plan tonight's placement prep and final year AIML project\"*\n"
            "- *\"Draft a friendly reply to Prof. Karthik Raj or Arjun\"*"
        )
        conn.execute(
            """
            INSERT INTO chat_messages (role, content, tools_used, created_at)
            VALUES (?, ?, ?, ?)
            """,
            ("assistant", welcome_msg, json.dumps(["get_daily_briefing"]), now_iso),
        )

    return True
