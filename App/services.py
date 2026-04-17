import base64
import datetime
import hashlib
import html
import io
import os
import platform
import random
import re
import secrets
import socket
import sys
import time

import geocoder
import nltk
import pandas as pd
import streamlit as st
from geopy.geocoders import Nominatim
from pdfminer.converter import TextConverter
from pdfminer.layout import LAParams
from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer.pdfpage import PDFPage

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Courses import (
    android_course,
    ds_course,
    interview_videos,
    ios_course,
    resume_videos,
    uiux_course,
    web_course,
)


@st.cache_resource
def download_nltk_data():
    nltk.download("stopwords", quiet=True)


download_nltk_data()


def _init_sqlite():
    import sqlite3

    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resume_analyzer.db")
    conn = sqlite3.connect(db_path, check_same_thread=False)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS user_data (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            sec_token TEXT, ip_add TEXT, host_name TEXT, dev_user TEXT,
            os_name_ver TEXT, latlong TEXT, city TEXT, state TEXT, country TEXT,
            act_name TEXT, act_mail TEXT, act_mob TEXT,
            Name TEXT, Email_ID TEXT, resume_score TEXT, Timestamp TEXT,
            Page_no TEXT, Predicted_Field TEXT, User_level TEXT,
            Actual_skills TEXT, Recommended_skills TEXT,
            Recommended_courses TEXT, pdf_name TEXT
        )
        """
    )
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS user_feedback (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            feed_name TEXT, feed_email TEXT, feed_score TEXT,
            comments TEXT, Timestamp TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def init_connection():
    try:
        import pymysql

        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            db="cv",
            cursorclass=pymysql.cursors.DictCursor,
        )
        return conn, "mysql"
    except Exception:
        pass

    try:
        import sqlite3

        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resume_analyzer.db")
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn, "sqlite"
    except Exception:
        return None, "none"


def init_database():
    try:
        _init_sqlite()
    except Exception:
        pass

    conn, db_type = init_connection()
    if conn is None or db_type == "sqlite":
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS user_data (
                ID INT NOT NULL AUTO_INCREMENT,
                sec_token varchar(32), ip_add varchar(64), host_name varchar(255),
                dev_user varchar(255), os_name_ver varchar(255), latlong varchar(64),
                city varchar(255), state varchar(255), country varchar(255),
                act_name varchar(255), act_mail varchar(255), act_mob varchar(32),
                Name varchar(500), Email_ID VARCHAR(500), resume_score VARCHAR(8),
                Timestamp VARCHAR(50), Page_no VARCHAR(12),
                Predicted_Field BLOB, User_level BLOB, Actual_skills BLOB,
                Recommended_skills BLOB, Recommended_courses BLOB,
                pdf_name varchar(255), PRIMARY KEY (ID)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS user_feedback (
                ID INT NOT NULL AUTO_INCREMENT,
                feed_name varchar(255), feed_email VARCHAR(255),
                feed_score VARCHAR(5), comments VARCHAR(1000),
                Timestamp VARCHAR(50), PRIMARY KEY (ID)
            )
            """
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception:
        pass


@st.cache_data(ttl=3600)
def get_system_info():
    sec_token = secrets.token_urlsafe(12)
    host_name = socket.gethostname()
    try:
        ip_add = socket.gethostbyname(host_name)
    except Exception:
        ip_add = "127.0.0.1"

    try:
        dev_user = os.getlogin()
    except Exception:
        dev_user = os.environ.get("USERNAME") or os.environ.get("USER") or "Unknown"

    os_name_ver = f"{platform.system()} {platform.release()}"

    try:
        g = geocoder.ip("me")
        latlong = g.latlng if g and g.latlng else [0, 0]
        geolocator = Nominatim(user_agent="resume_analyzer_app")
        if latlong != [0, 0]:
            location = geolocator.reverse(latlong, language="en")
            address = location.raw.get("address", {}) if location else {}
            city = address.get("city") or address.get("town") or address.get("village") or "Unknown"
            state = address.get("state", "Unknown")
            country = address.get("country", "Unknown")
        else:
            city = state = country = "Unknown"
    except Exception:
        city = state = country = "Unknown"
        latlong = [0, 0]

    return {
        "sec_token": sec_token,
        "host_name": host_name,
        "ip_add": ip_add,
        "dev_user": dev_user,
        "os_name_ver": os_name_ver,
        "latlong": latlong,
        "city": city,
        "state": state,
        "country": country,
    }


def get_csv_download_link(df, filename, text):
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    safe_filename = html.escape(filename, quote=True)
    safe_text = html.escape(text)
    return (
        f'<a href="data:file/csv;base64,{b64}" download="{safe_filename}" '
        f'style="text-decoration:none;color:white;background:linear-gradient(180deg,#10a37f 0%,#0f8b6f 100%);'
        f'padding:12px 18px;border-radius:12px;display:inline-block;margin:10px 0;font-weight:700;">⬇ {safe_text}</a>'
    )


def pdf_reader(file_path):
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(resource_manager, fake_file_handle, laparams=LAParams())
    page_interpreter = PDFPageInterpreter(resource_manager, converter)

    with open(file_path, "rb") as fh:
        for page in PDFPage.get_pages(fh, caching=True, check_extractable=True):
            page_interpreter.process_page(page)

    text = fake_file_handle.getvalue()
    converter.close()
    fake_file_handle.close()
    return text or ""


def show_pdf(file_path):
    try:
        with open(file_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" width="100%" height="760" type="application/pdf"></iframe>',
            unsafe_allow_html=True,
        )
    except Exception as error:
        st.error(f"Error displaying PDF: {error}")


def course_recommender(course_list, section_heading):
    section_heading("Recommended Courses", "Curated learning paths to strengthen your profile")
    no_of_reco = st.slider("Number of recommendations", 1, 10, min(5, len(course_list)) if course_list else 1, key="course_slider")
    shuffled_courses = list(course_list)
    random.shuffle(shuffled_courses)
    cols = st.columns(2)

    for idx, item in enumerate(shuffled_courses[:no_of_reco]):
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            continue
        c_name, c_link = item
        safe_name = html.escape(str(c_name))
        safe_link = html.escape(str(c_link), quote=True)
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="mini-card" style="margin-bottom:12px;">
                    <div style="font-size:0.88rem;color:#A1A1AA;margin-bottom:8px;">Learning resource</div>
                    <a href="{safe_link}" target="_blank" style="text-decoration:none;color:#F5F5F5;font-weight:700;font-size:1rem;line-height:1.5;">
                        {safe_name}
                    </a>
                </div>
                """,
                unsafe_allow_html=True,
            )


def insert_data(
    sec_token,
    ip_add,
    host_name,
    dev_user,
    os_name_ver,
    latlong,
    city,
    state,
    country,
    act_name,
    act_mail,
    act_mob,
    name,
    email,
    res_score,
    timestamp,
    no_of_pages,
    reco_field,
    cand_level,
    skills,
    recommended_skills,
    courses,
    pdf_name,
):
    try:
        conn, db_type = init_connection()
        if conn is None:
            return
        cursor = conn.cursor()
        sql = (
            """INSERT INTO user_data
            (sec_token,ip_add,host_name,dev_user,os_name_ver,latlong,city,state,country,
             act_name,act_mail,act_mob,Name,Email_ID,resume_score,Timestamp,Page_no,
             Predicted_Field,User_level,Actual_skills,Recommended_skills,
             Recommended_courses,pdf_name)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """
            if db_type == "sqlite"
            else
            """INSERT INTO user_data
            (sec_token,ip_add,host_name,dev_user,os_name_ver,latlong,city,state,country,
             act_name,act_mail,act_mob,Name,Email_ID,resume_score,Timestamp,Page_no,
             Predicted_Field,User_level,Actual_skills,Recommended_skills,
             Recommended_courses,pdf_name)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """
        )
        values = (
            str(sec_token),
            str(ip_add),
            str(host_name),
            str(dev_user),
            str(os_name_ver),
            str(latlong),
            str(city),
            str(state),
            str(country),
            str(act_name),
            str(act_mail),
            str(act_mob),
            str(name),
            str(email),
            str(res_score),
            str(timestamp),
            str(no_of_pages),
            str(reco_field),
            str(cand_level),
            str(skills),
            str(recommended_skills),
            str(courses),
            str(pdf_name),
        )
        cursor.execute(sql, values)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception:
        pass


def insertf_data(feed_name, feed_email, feed_score, comments, timestamp):
    try:
        conn, db_type = init_connection()
        if conn is None:
            return
        cursor = conn.cursor()
        placeholder = "?" if db_type == "sqlite" else "%s"
        sql = (
            f"INSERT INTO user_feedback (feed_name,feed_email,feed_score,comments,Timestamp) "
            f"VALUES ({placeholder},{placeholder},{placeholder},{placeholder},{placeholder})"
        )
        cursor.execute(sql, (str(feed_name), str(feed_email), str(feed_score), str(comments), str(timestamp)))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception:
        pass


def read_table(table_name):
    allowed_tables = {"user_data", "user_feedback"}
    if table_name not in allowed_tables:
        return pd.DataFrame()
    try:
        conn, _ = init_connection()
        if conn is None:
            return pd.DataFrame()
        query = f"SELECT * FROM {table_name}"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()


def sanitize_text(value, fallback="N/A"):
    if value is None:
        return fallback
    text = str(value).strip()
    return text if text else fallback


def sanitize_skills(skills):
    if not skills:
        return []
    cleaned = []
    seen = set()
    for skill in skills:
        text = sanitize_text(skill, "")
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(text)
    return cleaned


def extract_email(text):
    match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text or "")
    return match.group(0) if match else ""


def extract_phone(text):
    patterns = [
        r"(\+?\d{1,3}[\s\-]?\d{10,12})",
        r"(\+?\d[\d\s\-\(\)]{8,}\d)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text or "")
        if match:
            return match.group(0).strip()
    return ""


def extract_name(text):
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    for line in lines[:8]:
        if len(line.split()) in (2, 3, 4) and "resume" not in line.lower() and line.lower() != "cv":
            if not re.search(r"[@\d]", line):
                return line
    return ""


def extract_skills(text):
    skill_bank = [
        "python", "java", "c++", "c", "sql", "mysql", "postgresql", "mongodb",
        "excel", "power bi", "tableau", "machine learning", "deep learning",
        "data science", "pandas", "numpy", "scikit-learn", "tensorflow", "keras",
        "pytorch", "streamlit", "flask", "django", "fastapi", "html", "css",
        "javascript", "typescript", "react", "node", "node.js", "angular",
        "php", "laravel", "wordpress", "android", "kotlin", "flutter", "swift",
        "swiftui", "ios", "figma", "adobe xd", "ui", "ux", "wireframe",
        "prototyping", "git", "github", "docker"
    ]

    text_lower = (text or "").lower()
    found = []
    for skill in skill_bank:
        if skill in text_lower:
            if skill in {"ui", "ux", "sql", "html", "css", "c++", "c"}:
                found.append(skill.upper())
            else:
                found.append(skill.title())

    seen = set()
    cleaned = []
    for item in found:
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(item)
    return cleaned


def estimate_pages(file_path):
    try:
        with open(file_path, "rb") as f:
            return sum(1 for _ in PDFPage.get_pages(f, caching=True, check_extractable=True))
    except Exception:
        return 1


def get_candidate_level(resume_data, resume_text):
    upper_text = (resume_text or "").upper()
    no_of_pages = resume_data.get("no_of_pages")
    if isinstance(no_of_pages, str):
        try:
            no_of_pages = int(float(no_of_pages))
        except Exception:
            no_of_pages = None

    if any(token in upper_text for token in ["WORK EXPERIENCE", "PROFESSIONAL EXPERIENCE", "EXPERIENCE"]):
        return "Experienced"
    if any(token in upper_text for token in ["INTERNSHIP", "INTERNSHIPS", "TRAINEE"]):
        return "Intermediate"
    if isinstance(no_of_pages, (int, float)) and no_of_pages > 1 and any(token in upper_text for token in ["PROJECT", "PROJECTS", "CERTIFICATION", "CERTIFICATIONS"]):
        return "Intermediate"
    return "Fresher"


def predict_field_and_skills(current_skills):
    ds_kw = {
        "tensorflow", "keras", "pytorch", "machine learning", "deep learning",
        "flask", "streamlit", "data science", "artificial intelligence", "scikit-learn",
        "pandas", "numpy"
    }
    web_kw = {
        "react", "django", "node", "node.js", "php", "laravel", "wordpress",
        "javascript", "angular", "c#", "asp.net", "web development", "html", "css"
    }
    android_kw = {"android", "kotlin", "flutter", "xml", "kivy", "mobile", "android sdk"}
    ios_kw = {"ios", "swift", "cocoa", "xcode", "objective-c", "iphone", "swiftui"}
    uiux_kw = {"figma", "adobe xd", "ui", "ux", "sketch", "prototyping", "wireframe", "design system"}

    cleaned_skills = sanitize_skills(current_skills)
    skills_joined = " ".join(skill.lower() for skill in cleaned_skills)
    skill_set = {skill.lower() for skill in cleaned_skills}

    def matches(keywords):
        return any(keyword in skills_joined or keyword in skill_set for keyword in keywords)

    if matches(ds_kw):
        return "Data Science", [
            "Data Visualisation", "Predictive Analysis", "Statistical Modelling",
            "Data Mining", "ML Algorithms", "TensorFlow", "PyTorch", "Scikit-learn"
        ], ds_course
    if matches(web_kw):
        return "Web Development", ["React", "Django", "Node.js", "TypeScript", "GraphQL", "Docker"], web_course
    if matches(android_kw):
        return "Android Development", ["Kotlin", "Flutter", "Android SDK", "Room Database", "MVVM"], android_course
    if matches(ios_kw):
        return "iOS Development", ["Swift", "SwiftUI", "Core Data", "Combine", "Xcode"], ios_course
    if matches(uiux_kw):
        return "UI/UX Design", ["User Research", "Wireframing", "Prototyping", "Design Systems"], uiux_course
    return "NA", ["General Software Development"], None


def calculate_resume_score(resume_text):
    normalized_text = (resume_text or "").upper()
    score = 0
    scoring_items = [
        ("Objective / Summary", ["OBJECTIVE", "SUMMARY", "PROFILE"], 6),
        ("Education", ["EDUCATION", "SCHOOL", "COLLEGE", "UNIVERSITY"], 12),
        ("Experience", ["EXPERIENCE", "WORK EXPERIENCE", "PROFESSIONAL EXPERIENCE"], 16),
        ("Internships", ["INTERNSHIPS", "INTERNSHIP"], 6),
        ("Skills", ["SKILLS", "SKILL", "TECHNICAL SKILLS"], 7),
        ("Hobbies", ["HOBBIES"], 4),
        ("Interests", ["INTERESTS"], 5),
        ("Achievements", ["ACHIEVEMENTS", "ACHIEVEMENT", "AWARDS"], 13),
        ("Certifications", ["CERTIFICATIONS", "CERTIFICATION"], 12),
        ("Projects", ["PROJECTS", "PROJECT"], 19),
    ]

    breakdown = []
    for item_name, keywords, points in scoring_items:
        present = any(keyword in normalized_text for keyword in keywords)
        if present:
            score += points
        breakdown.append((item_name, present, points))
    return min(score, 100), breakdown


def get_file_digest(uploaded_file):
    if uploaded_file is None:
        return None
    data = uploaded_file.getvalue()
    return hashlib.sha256(data).hexdigest()


def save_uploaded_resume(uploaded_file):
    os.makedirs("./Uploaded_Resumes", exist_ok=True)
    safe_name = os.path.basename(uploaded_file.name)
    save_path = os.path.join("./Uploaded_Resumes", safe_name)
    with open(save_path, "wb") as file_handle:
        file_handle.write(uploaded_file.getbuffer())
    return save_path


def parse_resume_file(save_path):
    resume_text = pdf_reader(save_path)
    resume_data = {
        "name": extract_name(resume_text),
        "email": extract_email(resume_text),
        "mobile_number": extract_phone(resume_text),
        "skills": extract_skills(resume_text),
        "no_of_pages": estimate_pages(save_path),
    }
    return resume_data, resume_text


def build_analysis_results(act_name, act_mail, act_mob, uploaded_file):
    save_path = save_uploaded_resume(uploaded_file)
    resume_data, resume_text = parse_resume_file(save_path)
    if not resume_text.strip():
        raise ValueError("Could not extract text from the resume.")

    current_skills = sanitize_skills(resume_data.get("skills", []) or [])
    reco_field, recommended_skills, rec_course = predict_field_and_skills(current_skills)
    cand_level = get_candidate_level(resume_data, resume_text)
    resume_score, breakdown = calculate_resume_score(resume_text)
    sys_info = get_system_info()
    timestamp = datetime.datetime.fromtimestamp(time.time()).strftime("%Y-%m-%d_%H:%M:%S")

    parsed_name = sanitize_text(resume_data.get("name"))
    parsed_email = sanitize_text(resume_data.get("email"))
    parsed_phone = sanitize_text(resume_data.get("mobile_number"))
    parsed_pages = sanitize_text(resume_data.get("no_of_pages"))

    return {
        "save_path": save_path,
        "pdf_name": sanitize_text(uploaded_file.name),
        "resume_data": resume_data,
        "resume_text": resume_text,
        "current_skills": current_skills,
        "recommended_skills": recommended_skills,
        "reco_field": reco_field,
        "rec_course": rec_course,
        "cand_level": cand_level,
        "resume_score": resume_score,
        "breakdown": breakdown,
        "sys_info": sys_info,
        "timestamp": timestamp,
        "act_name": sanitize_text(act_name),
        "act_mail": sanitize_text(act_mail),
        "act_mob": sanitize_text(act_mob),
        "name_val": parsed_name,
        "email_val": parsed_email,
        "phone_val": parsed_phone,
        "pages_val": parsed_pages,
        "db_saved": False,
    }


def persist_analysis(results):
    if results.get("db_saved"):
        return results
    sys_info = results["sys_info"]
    insert_data(
        sys_info["sec_token"],
        sys_info["ip_add"],
        sys_info["host_name"],
        sys_info["dev_user"],
        sys_info["os_name_ver"],
        sys_info["latlong"],
        sys_info["city"],
        sys_info["state"],
        sys_info["country"],
        results["act_name"],
        results["act_mail"],
        results["act_mob"],
        results["name_val"],
        results["email_val"],
        results["resume_score"],
        results["timestamp"],
        results["pages_val"],
        results["reco_field"],
        results["cand_level"],
        str(results["current_skills"]),
        str(results["recommended_skills"]),
        str(results["rec_course"]),
        results["pdf_name"],
    )
    updated = dict(results)
    updated["db_saved"] = True
    return updated