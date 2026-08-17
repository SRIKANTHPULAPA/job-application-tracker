import sqlite3


DATABASE = "database/jobs.db"


conn = sqlite3.connect(DATABASE)


# =============================
# USERS TABLE
# =============================

conn.execute("""
CREATE TABLE IF NOT EXISTS users (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,

    email TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL

)
""")


# =============================
# JOBS TABLE
# =============================

conn.execute("""
CREATE TABLE IF NOT EXISTS jobs (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    company TEXT NOT NULL,

    role TEXT NOT NULL,

    location TEXT,

    job_url TEXT,

    applied_date TEXT,

    status TEXT,

    salary TEXT,

    notes TEXT,

    user_id INTEGER,

    interview_date TEXT,

    interview_round TEXT,

    interview_notes TEXT,

    follow_up_date TEXT,

    follow_up_status TEXT

)
""")


# =============================
# UPDATE EXISTING JOBS TABLE
# =============================

columns = conn.execute(
    "PRAGMA table_info(jobs)"
).fetchall()


column_names = [
    column[1]
    for column in columns
]


new_columns = {

    "user_id": "INTEGER",

    "interview_date": "TEXT",

    "interview_round": "TEXT",

    "interview_notes": "TEXT",

    "follow_up_date": "TEXT",

    "follow_up_status": "TEXT"

}


for column_name, column_type in new_columns.items():

    if column_name not in column_names:

        conn.execute(
            f"ALTER TABLE jobs ADD COLUMN {column_name} {column_type}"
        )


# =============================
# SAVE CHANGES
# =============================

conn.commit()


# =============================
# CLOSE DATABASE
# =============================

conn.close()


# =============================
# SUCCESS MESSAGE
# =============================

print("Database initialized successfully!")