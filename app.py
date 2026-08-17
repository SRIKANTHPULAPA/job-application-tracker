from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)

app.secret_key = "job-tracker-secret-key"

DATABASE = "database/jobs.db"


# =============================
# DATABASE CONNECTION
# =============================

def get_db_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


# =============================
# HOME / DASHBOARD
# =============================

@app.route("/")
def home():

    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    search = request.args.get("search", "")
    status = request.args.get("status", "")

    conn = get_db_connection()


    # Applications for logged-in user

    query = """
        SELECT * FROM jobs
        WHERE user_id = ?
    """

    params = [user_id]


    if search:

        query += """
            AND (company LIKE ? OR role LIKE ?)
        """

        search_value = f"%{search}%"

        params.extend([
            search_value,
            search_value
        ])


    if status:

        query += """
            AND status = ?
        """

        params.append(status)


    query += " ORDER BY id DESC"


    jobs = conn.execute(
        query,
        params
    ).fetchall()


    # =============================
    # ANALYTICS
    # =============================

    status_data = conn.execute(
        """
        SELECT status, COUNT(*) as count
        FROM jobs
        WHERE user_id = ?
        GROUP BY status
        """,
        (user_id,)
    ).fetchall()


    conn.close()


    analytics = {

        "Wishlist": 0,

        "Applied": 0,

        "Online Assessment": 0,

        "Interview": 0,

        "Offer": 0,

        "Rejected": 0

    }


    for row in status_data:

        if row["status"] in analytics:

            analytics[row["status"]] = row["count"]


    total = sum(analytics.values())


    if total > 0:

        interview_rate = round(
            (analytics["Interview"] / total) * 100,
            1
        )

    else:

        interview_rate = 0


    return render_template(
        "index.html",
        jobs=jobs,
        search=search,
        status=status,
        analytics=analytics,
        total=total,
        interview_rate=interview_rate
    )


# =============================
# REGISTER
# =============================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        password = request.form["password"]


        conn = get_db_connection()


        try:

            conn.execute(
                """
                INSERT INTO users
                (name, email, password)

                VALUES (?, ?, ?)
                """,
                (
                    name,
                    email,
                    password
                )
            )


            conn.commit()

            conn.close()


            return redirect("/login")


        except sqlite3.IntegrityError:

            conn.close()

            return "Email already registered."


    return render_template("register.html")


# =============================
# LOGIN
# =============================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]


        conn = get_db_connection()


        user = conn.execute(
            """
            SELECT * FROM users

            WHERE email = ?
            AND password = ?
            """,
            (
                email,
                password
            )
        ).fetchone()


        conn.close()


        if user:

            session["user_id"] = user["id"]

            session["user_name"] = user["name"]

            return redirect("/")


        return "Invalid email or password."


    return render_template("login.html")


# =============================
# LOGOUT
# =============================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# =============================
# ADD JOB
# =============================

@app.route("/add", methods=["GET", "POST"])
def add_job():

    if "user_id" not in session:
        return redirect("/login")


    if request.method == "POST":

        company = request.form["company"]

        role = request.form["role"]

        location = request.form["location"]

        job_url = request.form["job_url"]

        applied_date = request.form["applied_date"]

        status = request.form["status"]

        salary = request.form["salary"]

        notes = request.form["notes"]

        interview_date = request.form["interview_date"]

        interview_round = request.form["interview_round"]

        interview_notes = request.form["interview_notes"]

        follow_up_date = request.form["follow_up_date"]

        follow_up_status = request.form["follow_up_status"]

        user_id = session["user_id"]


        conn = get_db_connection()


        conn.execute(
            """
            INSERT INTO jobs
            (
                company,
                role,
                location,
                job_url,
                applied_date,
                status,
                salary,
                notes,
                user_id,
                interview_date,
                interview_round,
                interview_notes,
                follow_up_date,
                follow_up_status
            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,

            (
                company,
                role,
                location,
                job_url,
                applied_date,
                status,
                salary,
                notes,
                user_id,
                interview_date,
                interview_round,
                interview_notes,
                follow_up_date,
                follow_up_status
            )
        )


        conn.commit()

        conn.close()


        return redirect("/")


    return render_template("add_job.html")

@app.route("/job/<int:job_id>")
def job_details(job_id):

    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    conn = get_db_connection()

    job = conn.execute(
        """
        SELECT * FROM jobs
        WHERE id = ?
        AND user_id = ?
        """,
        (job_id, user_id)
    ).fetchone()

    conn.close()

    if job is None:
        return "Job not found", 404

    return render_template(
        "job_details.html",
        job=job
    )


# =============================
# EDIT JOB
# =============================

@app.route("/edit/<int:job_id>", methods=["GET", "POST"])
def edit_job(job_id):

    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]

    conn = get_db_connection()

    job = conn.execute(
        """
        SELECT * FROM jobs
        WHERE id = ?
        AND user_id = ?
        """,
        (job_id, user_id)
    ).fetchone()

    if job is None:
        conn.close()
        return "Job not found", 404

    if request.method == "POST":

        company = request.form["company"]
        role = request.form["role"]
        location = request.form["location"]
        job_url = request.form["job_url"]
        applied_date = request.form["applied_date"]
        status = request.form["status"]
        salary = request.form["salary"]
        notes = request.form["notes"]

        interview_date = request.form["interview_date"]
        interview_round = request.form["interview_round"]
        interview_notes = request.form["interview_notes"]

        follow_up_date = request.form["follow_up_date"]
        follow_up_status = request.form["follow_up_status"]

        conn.execute(
            """
            UPDATE jobs

            SET
                company = ?,
                role = ?,
                location = ?,
                job_url = ?,
                applied_date = ?,
                status = ?,
                salary = ?,
                notes = ?,
                interview_date = ?,
                interview_round = ?,
                interview_notes = ?,
                follow_up_date = ?,
                follow_up_status = ?

            WHERE id = ?
            AND user_id = ?
            """,
            (
                company,
                role,
                location,
                job_url,
                applied_date,
                status,
                salary,
                notes,
                interview_date,
                interview_round,
                interview_notes,
                follow_up_date,
                follow_up_status,
                job_id,
                user_id
            )
        )

        conn.commit()
        conn.close()

        return redirect("/")

    conn.close()

    return render_template(
        "edit_job.html",
        job=job
    )


# =============================
# DELETE JOB
# =============================

@app.route(
    "/delete/<int:job_id>",
    methods=["POST"]
)
def delete_job(job_id):

    if "user_id" not in session:

        return redirect("/login")


    user_id = session["user_id"]


    conn = get_db_connection()


    conn.execute(
        """
        DELETE FROM jobs

        WHERE id = ?
        AND user_id = ?
        """,
        (
            job_id,
            user_id
        )
    )


    conn.commit()

    conn.close()


    return redirect("/")


# =============================
# RUN APPLICATION
# =============================

if __name__ == "__main__":

    app.run(debug=True)