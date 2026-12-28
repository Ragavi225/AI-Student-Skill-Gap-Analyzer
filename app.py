from datetime import date
from flask import Flask, render_template_string, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from PyPDF2 import PdfReader
import sqlite3
import os
import uuid
app = Flask(__name__)
app.secret_key = "skillsync-project-secret-key"
DATABASE = "database/skillsync.db"

os.makedirs("database", exist_ok=True)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE TABLE
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            college TEXT NOT NULL,
            degree TEXT NOT NULL,
            year TEXT NOT NULL,
            career TEXT NOT NULL,
            skills TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS certificates (
            certificate_id TEXT PRIMARY KEY,
            student_id INTEGER UNIQUE,
            issued_on TEXT,
            status TEXT DEFAULT 'Valid',
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    conn.commit()
    conn.close()


create_table()


# REQUIRED SKILLS FOR EACH CAREER
career_skills = {
    "AI / ML Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "SQL", "Statistics", "Data Science"
    ],

    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI", "Statistics"
    ],

    "Data Scientist": [
        "Python", "Machine Learning", "SQL",
        "Statistics", "Data Science"
    ],

    "Software Developer": [
        "Python", "Java", "Data Structures",
        "Problem Solving", "SQL"
    ],

    "Web Developer": [
        "HTML", "CSS", "JavaScript", "React", "SQL"
    ]
}

# LEARNING RESOURCE RECOMMENDATIONS
learning_resources = {
    "Python": {
        "name": "Python Official Tutorial",
        "url": "https://docs.python.org/3/tutorial/"
    },
    "Java": {
        "name": "Java Programming Tutorials",
        "url": "https://dev.java/learn/"
    },
    "SQL": {
        "name": "W3Schools SQL Tutorial",
        "url": "https://www.w3schools.com/sql/"
    },
    "HTML": {
        "name": "HTML Tutorial",
        "url": "https://www.w3schools.com/html/"
    },
    "CSS": {
        "name": "CSS Tutorial",
        "url": "https://www.w3schools.com/css/"
    },
    "JavaScript": {
        "name": "JavaScript Guide",
        "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"
    },
    "React": {
        "name": "React Official Learn",
        "url": "https://react.dev/learn"
    },
    "Machine Learning": {
        "name": "Google Machine Learning Crash Course",
        "url": "https://developers.google.com/machine-learning/crash-course"
    },
    "Deep Learning": {
        "name": "DeepLearning.AI",
        "url": "https://www.deeplearning.ai/"
    },
    "Statistics": {
        "name": "Khan Academy Statistics",
        "url": "https://www.khanacademy.org/math/statistics-probability"
    },
    "Data Science": {
        "name": "IBM Data Science",
        "url": "https://www.ibm.com/think/topics/data-science"
    },
    "Excel": {
        "name": "Microsoft Excel Training",
        "url": "https://support.microsoft.com/en-us/excel"
    },
    "Power BI": {
        "name": "Microsoft Power BI Learning",
        "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"
    },
    "C": {
        "name": "Learn C Programming",
        "url": "https://www.learn-c.org/"
    },
    "C++": {
        "name": "Learn C++",
        "url": "https://www.learncpp.com/"
    },
    "Flask": {
        "name": "Flask Official Documentation",
        "url": "https://flask.palletsprojects.com/"
    },
    "Django": {
        "name": "Django Official Tutorial",
        "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/"
    },
    "Data Structures": {
        "name": "GeeksforGeeks Data Structures",
        "url": "https://www.geeksforgeeks.org/data-structures/"
    },
    "Problem Solving": {
        "name": "HackerRank Problem Solving",
        "url": "https://www.hackerrank.com/domains/algorithms"
    }
}


# COMMON PAGE DESIGN
page_style = """
<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 35px 15px;
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #080b18;
    color: white;
}

.container {
    max-width: 750px;
    margin: auto;
    padding: 35px;
    background: #191b36;
    border: 1px solid #39335e;
    border-radius: 18px;
}

h1 {
    color: #a78bfa;
}

h2, h3 {
    color: #d8d0ff;
}

p {
    color: #c4c2d8;
    line-height: 1.7;
}

label {
    display: block;
    margin: 18px 0 8px;
    color: #d5d3e8;
}

input, select, textarea {
    width: 100%;
    padding: 13px;
    background: #10152a;
    color: white;
    border: 1px solid #494268;
    border-radius: 8px;
    font-size: 15px;
}

button, .btn {
    display: inline-block;
    margin-top: 22px;
    padding: 13px 22px;
    border: none;
    border-radius: 9px;
    color: white;
    background: linear-gradient(100deg, #7547ed, #377fff);
    text-decoration: none;
    cursor: pointer;
    font-weight: bold;
}

a {
    color: #a78bfa;
    text-decoration: none;
}

.student-card {
    background: #10152a;
    border: 1px solid #39335e;
    padding: 20px;
    border-radius: 12px;
    margin: 18px 0;
}

.skill-item {
    padding: 12px;
    margin: 10px 0;
    background: #10152a;
    border-radius: 8px;
}

.match {
    color: #6ee7b7;
}

.missing {
    color: #fbbf24;
}

.score {
    font-size: 35px;
    color: #a78bfa;
    font-weight: bold;
}

.back {
    display: inline-block;
    margin-top: 25px;
}
</style>
"""


# HOME PAGE
@app.route("/")
def home():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>SkillSync | AI Career Intelligence</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    """ + page_style + """
  
     <style>
    body {
        padding: 0;
    }

    nav {
        padding: 22px 8%;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #101329;
        border-bottom: 1px solid #302b53;
    }

    .logo {
        font-size: 25px;
        font-weight: bold;
        color: #a78bfa;
    }

    nav a {
        margin-left: 22px;
    }

    .hero {
        min-height: 570px;
        padding: 90px 8%;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 40px;
        flex-wrap: wrap;
    }

    .hero-content {
        max-width: 570px;
    }

    .tag {
        color: #bba8ff;
        letter-spacing: 2px;
        font-size: 12px;
    }

    .hero h1 {
        color: white;
        font-size: clamp(38px, 5vw, 60px);
        line-height: 1.2;
    }

    .highlight {
        color: #a78bfa;
    }

    .hero p {
        color: #aaaac2;
        line-height: 1.9;
    }

    .preview {
        width: 340px;
        padding: 25px;
        background: #191b36;
        border: 1px solid #39335e;
        border-radius: 18px;
    }

    .sample {
        background: #24204e;
        padding: 18px;
        border-radius: 12px;
        margin: 15px 0;
    }

    .sample h2 {
        color: #a78bfa;
        font-size: 35px;
    }

    .features {
        padding: 65px 8%;
        background: #0d1021;
        text-align: center;
    }

    .cards {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 22px;
        margin-top: 35px;
    }

    .card {
        background: #191b36;
        border: 1px solid #39335e;
        border-radius: 15px;
        padding: 25px;
        text-align: left;
    }

    footer {
        padding: 25px;
        text-align: center;
        color: #8888a5;
    }
    </style>
</head>

<body>

<nav>
    <div class="logo">✦ SkillSync</div>

    <div>
        <a href="#features">Features</a>
        <a href="/assessment">Get Started →</a>
        <a href="/resume-analyzer">Resume Analyzer</a>
    </div>
</nav>

<section class="hero">

    <div class="hero-content">

        <div class="tag">✦ AI-POWERED CAREER INTELLIGENCE</div>

        <h1>
            Unlock Your
            <span class="highlight">Potential.</span>
            Shape Your Future.
        </h1>

        <p>
            Discover your technical skills, identify missing
            skills and explore a smarter learning path
            towards your dream career.
        </p>

        <a href="/assessment" class="btn">
            Explore Platform →
        </a>
        <a href="/resume-analyzer" class="btn">
    Upload Your Resume →
</a>

        <a href="#features" class="btn">
            Discover More
        </a>

    </div>

    <div class="preview">

        <h3>◈ Skill Intelligence</h3>

        <p>SAMPLE DASHBOARD PREVIEW</p>

        <div class="sample">
            <small>Illustrative Skill Readiness</small>
            <h2>72%</h2>
            <small>Sample data only</small>
        </div>

        <p>Python — 85%</p>
        <p>Machine Learning — 65%</p>
        <p>SQL — 75%</p>
        <p>Data Science — 45%</p>

    </div>

</section>

<section class="features" id="features">

    <h1>Intelligence Meets Your Ambition</h1>

    <p>Understand your skills and discover opportunities to improve.</p>

    <div class="cards">

        <div class="card">
            <h2>◈ Resume Intelligence</h2>
            <p>
                Understand your technical skill profile
                and explore your current abilities.
            </p>
        </div>

        <div class="card">
            <h2>⌘ Skill Gap Detection</h2>
            <p>
                Compare your skills with your desired career
                and identify areas to develop.
            </p>
        </div>

        <div class="card">
            <h2>✧ Learning Path</h2>
            <p>
                Discover recommended topics to improve
                your technical knowledge.
            </p>
        </div>

    </div>

</section>

<footer>
    © 2026 SkillSync | AI-Based Student Skill Gap Analyzer
</footer>

</body>
</html>
""")


# STUDENT ASSESSMENT
@app.route("/assessment", methods=["GET", "POST"])
def assessment():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        college = request.form.get("college", "").strip()
        degree = request.form.get("degree", "").strip()
        year = request.form.get("year", "").strip()
        career = request.form.get("career", "").strip()
        skills = request.form.get("skills", "").strip()

        if not all([name, email, college, degree, year, career, skills]):
            return "Please complete all the fields."

        conn = get_db_connection()

        cursor = conn.execute("""
            INSERT INTO students
            (name, email, college, degree, year, career, skills)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, email, college, degree, year, career, skills))

        student_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return redirect(url_for("analyze", student_id=student_id))

    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Student Assessment | SkillSync</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    """ + page_style + """
</head>

<body>

<div class="container">

    <h1>Student Assessment</h1>

    <p>
        Tell us about yourself and your career goals.
        Let's discover your skill development journey!
    </p>

    <form method="POST">

        <label>Full Name</label>
        <input type="text" name="name"
               placeholder="Enter your name" required>

        <label>Email Address</label>
        <input type="email" name="email"
               placeholder="Enter your email" required>

        <label>College Name</label>
        <input type="text" name="college"
               placeholder="Enter your college" required>

        <label>Degree / Department</label>
        <input type="text" name="degree"
               placeholder="Example: B.Tech AI & DS" required>

        <label>Year of Study</label>
        <select name="year" required>
            <option value="">Select year</option>
            <option>1st Year</option>
            <option>2nd Year</option>
            <option>3rd Year</option>
            <option>4th Year</option>
        </select>

        <label>Target Career Role</label>
        <select name="career" required>
            <option value="">Select career</option>
            <option>Data Scientist</option>
            <option>AI / ML Engineer</option>
            <option>Data Analyst</option>
            <option>Software Developer</option>
            <option>Web Developer</option>
        </select>

        <label>Your Current Technical Skills</label>
       <textarea name="skills" rows="4"
    placeholder="Example: Python, Java, SQL, HTML"
    required>{{ skills_from_resume }}</textarea>
        <button type="submit">Submit Assessment →</button>

    </form>

    <a href="/" class="back">← Back to Home</a>

</div>

</body>
</html>
""", skills_from_resume=session.pop("resume_skills", ""))

@app.route("/dashboard/<int:student_id>")
def dashboard(student_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    progress = conn.execute(
        "SELECT * FROM learning_progress WHERE student_id = ?",
        (student_id,)
    ).fetchall()

    certificate = conn.execute(
        "SELECT * FROM certificates WHERE student_id = ?",
        (student_id,)
    ).fetchone()

    conn.close()

    if not student:
        return "Student not found"

    required_skills = career_skills.get(student["career"], [])

    total = len(required_skills)

    completed_skills = {
    item["skill"]
    for item in progress
    if item["status"] == "Completed"
    }

    completed = sum(
    1 for skill in required_skills
    if skill in completed_skills
    )

    percentage = round(completed / total * 100) if total else 0
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>SkillSync Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                font-family: Arial, sans-serif;
                background: #090d1e;
                color: white;
                padding: 30px;
            }

            .header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                margin-bottom: 30px;
            }

            .logo {
                color: #a78bfa;
                font-size: 27px;
                font-weight: bold;
            }

            .welcome {
                color: #c4b5fd;
            }

            .grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 20px;
                margin-top: 25px;
            }

            .card {
                background: linear-gradient(135deg, #191d38, #252047);
                padding: 25px;
                border: 1px solid #39335e;
                border-radius: 18px;
            }

            .card h3 {
                color: #c4b5fd;
            }

            .number {
                font-size: 35px;
                font-weight: bold;
                color: #a78bfa;
            }

            .progress-bg {
                background: #33304c;
                height: 12px;
                border-radius: 20px;
                overflow: hidden;
                margin-top: 15px;
            }

            .progress-fill {
                background: linear-gradient(90deg, #8b5cf6, #38bdf8);
                height: 100%;
                width: {{ percentage }}%;
                border-radius: 20px;
            }

            .profile {
                margin-bottom: 20px;
            }

            .links {
                margin-top: 30px;
            }

            .links a {
                display: inline-block;
                text-decoration: none;
                color: white;
                background: #7048e8;
                padding: 13px 20px;
                border-radius: 10px;
                margin: 7px;
            }

            .links a:hover {
                background: #9270ff;
            }

            .status {
                color: #6ee7b7;
                font-weight: bold;
            }

            @media(max-width: 600px) {
                body {
                    padding: 18px;
                }
            }
        </style>
    </head>

    <body>

        <div class="header">
            <div class="logo">✦ SkillSync</div>
            <div class="welcome">Student Dashboard</div>
        </div>

        <div class="card profile">
            <h1>Welcome, {{ student['name'] }}!</h1>
            <p>{{ student['college'] }}</p>
            <p>Email: {{ student['email'] }}</p>
            <p>Career Goal: {{ student['career'] }}</p>
        </div>

        <div class="grid">

            <div class="card">
                <h3>Learning Progress</h3>
                <div class="number">{{ percentage }}%</div>
                <div class="progress-bg">
                    <div class="progress-fill"></div>
                </div>
                <p>{{ completed }} of {{ total }} skills completed</p>
            </div>

            <div class="card">
                <h3>Completed Skills</h3>
                <div class="number">{{ completed }}</div>
                <p>Skills successfully completed</p>
            </div>

            <div class="card">
                <h3>Remaining Skills</h3>
                <div class="number">{{ total - completed }}</div>
                <p>Skills to continue learning</p>
            </div>

            <div class="card">
                <h3>Certificate</h3>
                {% if certificate %}
                    <p class="status">✓ {{ certificate['status'] }}</p>
                    <p>{{ certificate['certificate_id'] }}</p>
                {% else %}
                    <p>Not yet issued</p>
                {% endif %}
            </div>

        </div>

        <div class="card links">
            <h2>Explore SkillSync</h2>
            <a href="/analyze/{{ student_id }}">Skill Gap Analysis</a>
            <a href="/roadmap/{{ student_id }}">Learning Roadmap</a>
            <a href="/certificate/{{ student_id }}">Certificate</a>
            <a href="/">Home</a>
        </div>

    </body>
    </html>
       """,
        student=student,
        student_id=student_id,
        percentage=percentage,
        completed=completed,
        total=total,
        certificate=certificate
    )
# VIEW REGISTERED STUDENTS
@app.route("/view-students")
def view_students():

    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Registered Students | SkillSync</title>
    """ + page_style + """
</head>

<body>

<div class="container">

    <h1>Registered Students</h1>

    {% if students %}

        {% for student in students %}

            <div class="student-card">

                <h3>{{ student['name'] }}</h3>

                <p>Email: {{ student['email'] }}</p>
                <p>College: {{ student['college'] }}</p>
                <p>Career Goal: {{ student['career'] }}</p>

                <a class="btn"
                   href="/analyze/{{ student['id'] }}">
                   Analyze Skills →
                </a>

            </div>

        {% endfor %}

    {% else %}

        <p>No students registered yet.</p>

    {% endif %}

    <a href="/" class="back">← Back to Home</a>

</div>

</body>
</html>
""", students=students)


# SKILL GAP ANALYSIS

@app.route("/analyze/<int:student_id>")
def analyze(student_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    conn.close()

    if student is None:
        return "Student not found", 404

    current_skills = [
        skill.strip().lower()
        for skill in student["skills"].split(",")
        if skill.strip()
    ]

    required_skills = career_skills.get(student["career"], [])

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in current_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in current_skills
    ]
    recommended_resources = [
    {
        "skill": skill,
        "name": learning_resources[skill]["name"],
        "url": learning_resources[skill]["url"]
    }
    for skill in missing_skills
    if skill in learning_resources
]
    total_skills = len(required_skills)

    match_percentage = (
        round(len(matched_skills) / total_skills * 100)
        if total_skills > 0 else 0
    )

    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>SkillSync Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    """ + page_style + """

    <style>
        .score-circle {
            width: 150px;
            height: 150px;
            border-radius: 50%;
            margin: 25px auto;
            display: flex;
            align-items: center;
            justify-content: center;
            background: conic-gradient(
                #a78bfa {{ match_percentage * 3.6 }}deg,
                #34304e 0deg
            );
        }

        .score-inner {
            width: 120px;
            height: 120px;
            border-radius: 50%;
            background: #191b36;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }

        .score-number {
            font-size: 32px;
            color: #a78bfa;
            font-weight: bold;
        }

        .progress {
            height: 12px;
            background: #34304e;
            border-radius: 20px;
            overflow: hidden;
            margin: 15px 0;
        }

        .progress-fill {
            height: 100%;
            width: {{ match_percentage }}%;
            background: linear-gradient(90deg, #7547ed, #377fff);
            border-radius: 20px;
        }

        .columns {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 18px;
            margin-top: 25px;
        }

        .skill-box {
            background: #10152a;
            border: 1px solid #39335e;
            padding: 20px;
            border-radius: 12px;
        }

        .match-item {
            color: #6ee7b7;
            padding: 10px;
            margin: 8px 0;
            background: #142d2b;
            border-radius: 7px;
        }

        .missing-item {
            color: #fbbf24;
            padding: 10px;
            margin: 8px 0;
            background: #302817;
            border-radius: 7px;
        }
    </style>
</head>

<body>

<div class="container">

    <h1>✦ SkillSync Dashboard</h1>

    <p>Welcome, {{ student['name'] }}!</p>

    <h2>Your Career Profile</h2>

    <p><b>College:</b> {{ student['college'] }}</p>
    <p><b>Degree:</b> {{ student['degree'] }}</p>
    <p><b>Year:</b> {{ student['year'] }}</p>
    <p><b>Target Career:</b> {{ student['career'] }}</p>

    <hr>

    <h2>Your Skill Match</h2>

    <div class="score-circle">
        <div class="score-inner">
            <div class="score-number">{{ match_percentage }}%</div>
            <small>Skill Match</small>
        </div>
    </div>

    <div class="progress">
        <div class="progress-fill"></div>
    </div>

    <p style="text-align:center;">
        {{ matched_skills|length }} out of
        {{ total_skills }} required skills matched
    </p>

    <div class="columns">

        <div class="skill-box">
            <h3 style="color:#6ee7b7;">✓ Matched Skills</h3>

            {% for skill in matched_skills %}
                <div class="match-item">✓ {{ skill }}</div>
            {% else %}
                <p>No matching skills yet.</p>
            {% endfor %}
        </div>

        <div class="skill-box">
            <h3 style="color:#fbbf24;">➜ Skills to Learn</h3>

            {% for skill in missing_skills %}
                <div class="missing-item">➜ {{ skill }}</div>
            {% else %}
                <p>All required skills matched!</p>
            {% endfor %}
        </div>

    </div>

 <h2>Recommended Learning Resources</h2>

{% for resource in recommended_resources %}

    <div class="skill-box" style="margin:12px 0;">

        <h3>{{ resource.skill }}</h3>

        <p>{{ resource.name }}</p>

        <a href="{{ resource.url }}"
           target="_blank"
           rel="noopener noreferrer">
           Start Learning →
        </a>

    </div>

{% else %}

    <p>No additional resources available.</p>

{% endfor %}

    <a href="/view-students" class="btn">View Students</a>
    <a href="/roadmap/{{ student['id'] }}" class="btn">
    ✦ Open Learning Roadmap
</a>
    <a href="/assessment" class="btn">New Assessment</a>

    <a href="/" class="back">← Home</a>

</div>

</body>
</html>
""",
        student=student,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        match_percentage=match_percentage,
        total_skills=total_skills,
recommended_resources=recommended_resources
    )

# PERSONALIZED LEARNING ROADMAP
@app.route("/roadmap/<int:student_id>", methods=["GET", "POST"])
def roadmap(student_id):

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            skill TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Not Started',
            UNIQUE(student_id, skill)
        )
    """)

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student not found", 404

    required_skills = career_skills.get(student["career"], [])

    if request.method == "POST":

        skill = request.form.get("skill")
        status = request.form.get("status")

        if skill in required_skills and status in [
            "Not Started", "In Progress", "Completed"
        ]:

            conn.execute("""
                INSERT INTO learning_progress
                (student_id, skill, status)
                VALUES (?, ?, ?)
                ON CONFLICT(student_id, skill)
                DO UPDATE SET status = excluded.status
            """, (student_id, skill, status))

            conn.commit()

    progress_rows = conn.execute(
        "SELECT skill, status FROM learning_progress WHERE student_id = ?",
        (student_id,)
    ).fetchall()

    conn.close()

    progress = {
        row["skill"]: row["status"]
        for row in progress_rows
    }

    roadmap_skills = [
        {
            "skill": skill,
            "status": progress.get(skill, "Not Started")
        }
        for skill in required_skills
    ]

    completed = sum(
        1 for item in roadmap_skills
        if item["status"] == "Completed"
    )

    total = len(roadmap_skills)

    in_progress = sum(
        1 for item in roadmap_skills
        if item["status"] == "In Progress"
    )

    not_started = sum(
        1 for item in roadmap_skills
        if item["status"] == "Not Started"
    )
    progress_percentage = (
        round(completed / total * 100)
        if total > 0 else 0
    )

    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Learning Roadmap | SkillSync</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    """ + page_style + """
    <style>
        .roadmap-card {
            background: #10152a;
            border: 1px solid #39335e;
            border-radius: 12px;
            padding: 20px;
            margin: 18px 0;
        }

        .roadmap-card select {
            margin-top: 12px;
        }

     .progress {
    width: 100%;
    height: 24px;
    background: #34304e;
    border-radius: 20px;
    overflow: hidden;
    margin: 18px 0;
    border: 1px solid #514879;
}

.progress-fill {
    height: 100%;
    width: {{ progress_percentage }}%;
    background: linear-gradient(90deg, #7547ed, #377fff);
    border-radius: 20px;
    transition: width 0.5s ease;
}
    </style>
</head>

<body>

<div class="container">

    <h1>✦ Personalized Learning Roadmap</h1>

    <h2>Welcome, {{ student['name'] }}!</h2>

    <p>Career Goal: {{ student['career'] }}</p>

    <hr>

    <h2>Your Learning Progress</h2>

    <h1>{{ progress_percentage }}%</h1>

    <div class="progress">
        <div class="progress-fill"></div>
    </div>

    <p>{{ completed }} of {{ total }} skills completed</p>
    <h2>Progress Summary</h2>
    
<div class="roadmap-card">
    <p>Total Skills: {{ total }}</p>
    <p>Completed: {{ completed }}</p>
    <p>In Progress: {{ in_progress }}</p>
    <p>Not Started: {{ not_started }}</p>
</div>
    <h2>My Learning Path</h2>

    {% for item in roadmap_skills %}

        <div class="roadmap-card">

           <h3>{{ item.skill }}</h3>

{% if item.skill in learning_resources %}
    <p>
        <a href="{{ learning_resources[item.skill]['url'] }}"
           target="_blank"
           rel="noopener noreferrer">
           Learn {{ item.skill }} →
        </a>
    </p>
{% endif %}
            <p>Current Status: {{ item.status }}</p>

            <form method="POST">

                <input type="hidden"
                       name="skill"
                       value="{{ item.skill }}">

                <select name="status" required>
                    <option value="Not Started"
                        {% if item.status == 'Not Started' %}selected{% endif %}>
                        Not Started
                    </option>

                    <option value="In Progress"
                        {% if item.status == 'In Progress' %}selected{% endif %}>
                        In Progress
                    </option>

                    <option value="Completed"
                        {% if item.status == 'Completed' %}selected{% endif %}>
                        Completed
                    </option>
                </select>

                <button type="submit">Update Progress</button>

            </form>

        </div>

    {% endfor %}

    <a href="/view-students" class="btn">View Students</a>

    <a href="/analyze/{{ student.id }}" class="btn">
        Back to Analysis
    </a>
    <a href="/certificate/{{ student.id }}" class="btn">
    View Completion Certificate 🎓
</a>
    <a href="/" class="back">← Home</a>

</div>

</body>
</html>
""",
        student=student,
        roadmap_skills=roadmap_skills,
        completed=completed,
        total=total,
        progress_percentage=progress_percentage,
        in_progress=in_progress,
        not_started=not_started
    )
# CERTIFICATE PAGE
@app.route("/certificate/<int:student_id>")
def certificate(student_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    progress_rows = conn.execute(
        "SELECT status FROM learning_progress WHERE student_id = ?",
        (student_id,)
    ).fetchall()

    conn.close()

    if student is None:
        return "Student not found", 404

    required_skills = career_skills.get(student["career"], [])

    completed = sum(
        1 for row in progress_rows
        if row["status"] == "Completed"
    )

    if not required_skills or completed < len(required_skills):
        return "Complete all required skills to unlock your certificate."

    completion_date = date.today().strftime("%B %d, %Y")

    conn = get_db_connection()

    existing_certificate = conn.execute(
        "SELECT certificate_id FROM certificates WHERE student_id = ?",
        (student_id,)
    ).fetchone()

    if existing_certificate:
        certificate_id = existing_certificate["certificate_id"]
    else:
        certificate_id = "SKS-" + uuid.uuid4().hex[:10].upper()

        conn.execute("""
            INSERT INTO certificates
            (certificate_id, student_id, issued_on, status)
            VALUES (?, ?, ?, ?)
        """, (
            certificate_id,
            student_id,
            completion_date,
            "Valid"
        ))

        conn.commit()

    
    return render_template_string("""
      <!DOCTYPE html>
<html>
<head>
<title>SkillSync | Achievement Award</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 35px;
    background: #171027;
    font-family: Georgia, serif;
}

.certificate {
    max-width: 1150px;
    min-height: 720px;
    margin: auto;
    padding: 15px;
    background: linear-gradient(135deg, #27164d, #100b27);
    border: 3px solid #d7b45a;
    box-shadow: 0 0 30px #000;
}

.inner {
    min-height: 680px;
    border: 1px solid #d7b45a;
    padding: 35px;
    text-align: center;
    color: #fff;
    position: relative;
}

.corner {
    position: absolute;
    color: #d7b45a;
    font-size: 42px;
}

.top-left { top: 12px; left: 18px; }
.top-right { top: 12px; right: 18px; }
.bottom-left { bottom: 12px; left: 18px; }
.bottom-right { bottom: 12px; right: 18px; }

.brand {
    font-family: Arial, sans-serif;
    color: #e4c16d;
    font-size: 32px;
    font-weight: bold;
    letter-spacing: 4px;
}

.tagline {
    color: #c5b4e7;
    font-family: Arial, sans-serif;
    font-size: 10px;
    letter-spacing: 5px;
    margin-top: 8px;
}

.divider {
    width: 180px;
    height: 2px;
    background: #d7b45a;
    margin: 25px auto;
}

.eyebrow {
    color: #d7b45a;
    font-family: Arial, sans-serif;
    letter-spacing: 5px;
    font-size: 12px;
}

h1 {
    color: #f0d58c;
    font-size: 49px;
    margin: 18px 0;
    font-weight: normal;
}

.intro {
    color: #ded6ee;
    font-size: 18px;
}

.student-name {
    color: #ffffff;
    font-size: 48px;
    font-weight: bold;
    margin: 22px 0;
    border-bottom: 1px solid #d7b45a;
    display: inline-block;
    padding: 0 35px 12px;
}

.description {
    color: #ded6ee;
    font-size: 17px;
}

.career {
    color: #e4c16d;
    font-size: 28px;
    font-weight: bold;
    margin: 20px 0;
}

.medal {
    width: 90px;
    height: 90px;
    border: 4px double #e4c16d;
    border-radius: 50%;
    margin: 22px auto;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    color: #e4c16d;
}

.medal .star {
    font-size: 32px;
}

.medal small {
    font-family: Arial, sans-serif;
    font-size: 9px;
    letter-spacing: 2px;
}

.date {
    color: #ded6ee;
    font-size: 15px;
    margin-top: 15px;
}

.signature {
    margin-top: 25px;
    color: #e4c16d;
    font-size: 15px;
}

.signature-line {
    width: 200px;
    border-top: 1px solid #d7b45a;
    margin: 10px auto;
}

.footer {
    color: #bba9df;
    font-family: Arial, sans-serif;
    font-size: 10px;
    letter-spacing: 3px;
    margin-top: 20px;
}

.print-btn {
    display: block;
    margin: 25px auto;
    background: #d7b45a;
    color: #21133e;
    border: none;
    padding: 15px 30px;
    border-radius: 6px;
    font-size: 16px;
    font-weight: bold;
    cursor: pointer;
}

@page {
    size: A4 landscape;
    margin: 5mm;
}

@media print {
    body {
        padding: 0;
        background: white;
        -webkit-print-color-adjust: exact;
        print-color-adjust: exact;
    }

    .certificate {
        max-width: none;
        min-height: 190mm;
        box-shadow: none;
    }

    .inner {
        min-height: 178mm;
    }

    .print-btn {
        display: none;
    }
}
</style>
</head>

<body>

<div class="certificate">
<div class="inner">

    <div class="corner top-left">✦</div>
    <div class="corner top-right">✦</div>
    <div class="corner bottom-left">✦</div>
    <div class="corner bottom-right">✦</div>

    <div class="brand">SKILLSYNC</div>
    <div class="tagline">LEARN • UPSKILL • GROW</div>

    <div class="divider"></div>

    <div class="eyebrow">DISTINCTION IN LEARNING</div>

    <h1>Certificate of Achievement</h1>

    <p class="intro">This certificate is proudly awarded to</p>

    <div class="student-name">
        {{ student['name'] }}
    </div>

    <p class="description">
        For successfully completing the learning roadmap in
    </p>

    <div class="career">
        {{ student['career'] }}
    </div>

    <p class="description">
        and demonstrating commitment to continuous learning.
    </p>

    <div class="medal">
        <span class="star">★</span>
        <small>EXCELLENCE</small>
    </div>

    <div class="date">
        Awarded on: <strong>{{ completion_date }}</strong>
    </div>
    <div class="date">
    Certificate ID: <strong>{{ certificate_id }}</strong>
</div>

    <div class="signature">
        <div class="signature-line"></div>
        <strong>SKILLSYNC TEAM</strong>
        <p>Authorized Signatory</p>
    </div>

    <div class="footer">
        SKILLSYNC | STUDENT SKILL DEVELOPMENT PLATFORM
    </div>

</div>
</div>

<button class="print-btn" onclick="window.print()">
    Download / Print Certificate
</button>

</body>
</html>
    """,
student=student,
completion_date=completion_date,
certificate_id=certificate_id
    )



# CERTIFICATE VERIFICATION
@app.route("/verify-certificate", methods=["GET", "POST"])
def verify_certificate():
    result = None

    if request.method == "POST":
        certificate_id = request.form.get("certificate_id")

        conn = get_db_connection()
        result = conn.execute(
    "SELECT * FROM certificates WHERE certificate_id = ?",
    (certificate_id.strip(),)
).fetchone()
        print("DATABASE RESULT:", result)
        conn.close()

    return render_template_string("""
       <!DOCTYPE html>
<html>
<head>
    <title>Certificate Verification | SkillSync</title>
    """ + page_style + """
    <style>
        .verify-card {
            text-align: center;
            padding: 25px;
            background: #10152a;
            border: 1px solid #514879;
            border-radius: 15px;
        }

        .verify-icon {
            font-size: 55px;
            color: #a78bfa;
        }

        button {
            width: 100%;
        }

        .result {
            margin-top: 25px;
            padding: 20px;
            border-radius: 12px;
            background: #24204e;
        }
    </style>
</head>
<body>

<div class="container">

    <div class="verify-card">

        <div class="verify-icon">✦</div>

        <h1>Certificate Verification</h1>

        <p>
            Verify the authenticity of a SkillSync achievement certificate.
        </p>

        <form method="POST">

            <label>Enter Certificate ID</label>

            <input type="text"
                   name="certificate_id"
                   placeholder="Example: SKS-XXXXXXXXXX"
                   required>

            <button type="submit">
                Verify Certificate →
            </button>

        </form>

        {% if result and result['status'] == 'Valid' %}

            <div class="result">
                <h2 style="color:#6ee7b7;">✓ Certificate Verified</h2>
                <p>Certificate ID: {{ result['certificate_id'] }}</p>
                <p>Status: {{ result['status'] }}</p>
            </div>

        {% elif result %}

            <div class="result">
                <h2 style="color:#fbbf24;">Certificate Not Valid</h2>
                <p>Status: {{ result['status'] }}</p>
            </div>

        {% elif request.method == 'POST' %}

            <div class="result">
                <h2 style="color:#f87171;">✕ Certificate Not Found</h2>
                <p>Please check the Certificate ID and try again.</p>
            </div>

        {% endif %}

        <a href="/" class="back">← Back to Home</a>

    </div>

</div>

</body>
</html>

       """, result=result)


# RESUME ANALYZER
# RESUME ANALYZER
@app.route("/resume-analyzer", methods=["GET", "POST"])
def resume_analyzer():

    extracted_skills = []
    resume_text = ""
    error = ""

    skill_list = [
        "Python", "Java", "SQL", "HTML", "CSS",
        "JavaScript", "React", "Machine Learning",
        "Deep Learning", "Data Science", "Statistics",
        "Excel", "Power BI", "C", "C++",
        "Flask", "Django", "Data Structures"
    ]

    if request.method == "POST":

        file = request.files.get("resume")

        if not file or file.filename == "":
            error = "Please select a PDF resume."

        elif not file.filename.lower().endswith(".pdf"):
            error = "Only PDF files are allowed."

        else:
            filename = secure_filename(file.filename)

            if not filename:
                error = "Invalid filename."

            else:
                filepath = os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )

                try:
                    file.save(filepath)

                    reader = PdfReader(filepath)

                    resume_text = " ".join(
                        page.extract_text() or ""
                        for page in reader.pages
                    )

                    if not resume_text.strip():
                        error = "No readable text found in this PDF."

                    else:
                        for skill in skill_list:
                            if skill.lower() in resume_text.lower():
                                extracted_skills.append(skill)
                    session["resume_skills"] = ", ".join(extracted_skills)
                except Exception:
                    error = "Unable to read this PDF. Please try another file."

                finally:
                    if os.path.exists(filepath):
                        os.remove(filepath)
     
   
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Resume Analyzer | SkillSync</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    """ + page_style + """

</head>

<body>

<div class="container">

    <h1>✦ Resume Intelligence</h1>

    <p>
        Upload your resume and discover the technical skills
        mentioned in your document.
    </p>

    <form method="POST" enctype="multipart/form-data">

        <label>Select Your Resume (PDF)</label>

        <input type="file"
               name="resume"
               accept=".pdf,application/pdf"
               required>

        <button type="submit">
            Analyze Resume →
        </button>

    </form>

    {% if error %}
        <p style="color:#f87171;">{{ error }}</p>
    {% endif %}

    {% if extracted_skills %}

        <hr>

        <h2>✓ Skills Identified</h2>

        <p>
            We identified {{ extracted_skills|length }}
            technical skills in your resume.
        </p>

        {% for skill in extracted_skills %}
            <div class="skill-item match">
                ✓ {{ skill }}
            </div>
        {% endfor %}

    {% elif resume_text and not error %}

        <h2>No Listed Skills Found</h2>
        <p>Try uploading a resume containing technical skills.</p>

    {% endif %}

    <a href="/" class="back">← Back to Home</a>

</div>

</body>
</html>
""",
        extracted_skills=extracted_skills,
        resume_text=resume_text,
        error=error
    )



# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)
