import datetime
import html
import random
import time

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_tags import st_tags

from services import (
    build_analysis_results,
    course_recommender,
    get_csv_download_link,
    get_file_digest,
    init_connection,
    init_database,
    insertf_data,
    persist_analysis,
    read_table,
    resume_videos,
    interview_videos,
    show_pdf,
)
from ui import section_heading


def initialize_session_state():
    init_database()
    defaults = {
        "analysis_complete": False,
        "analysis_results": None,
        "last_processed_digest": None,
        "admin_authenticated": False,
        "current_section": "👤 User",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_analysis_state():
    st.session_state.analysis_complete = False
    st.session_state.analysis_results = None
    st.session_state.last_processed_digest = None


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center;padding:10px 0 16px 0;">
                <div style="font-size:2rem;margin-bottom:8px;">✦</div>
                <div style="font-size:1.2rem;font-weight:800;">Navigation</div>
                <div style="color:#A1A1AA;font-size:0.92rem;margin-top:6px;">Move through the analyzer</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        activities = ["👤 User", "💬 Feedback", "ℹ️ About", "🔐 Admin"]
        choice = st.radio("Choose an option", activities, label_visibility="collapsed", 
                         index=activities.index(st.session_state.current_section))
        
        # Detect section change and trigger clean rerun
        if choice != st.session_state.current_section:
            st.session_state.current_section = choice
            st.rerun()
        
        st.markdown("<div style='height:24px;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div class="mini-card">
                <div style="font-size:0.82rem;color:#A1A1AA;margin-bottom:8px;">Built by</div>
                <div style="font-weight:800;font-size:1rem;">Manish Kumar</div>
                <div style="color:#A1A1AA;font-size:0.9rem;margin-top:8px;line-height:1.6;">
                    Modern AI resume insights with a cleaner and more premium interface.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return st.session_state.current_section


def render_score_breakdown(breakdown):
    cols = st.columns(2)
    for idx, (item_name, present, points) in enumerate(breakdown):
        status = "✅ Present" if present else "❌ Missing"
        color = "#10b981" if present else "#ef4444"
        safe_item_name = html.escape(str(item_name))
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="mini-card" style="margin-bottom:12px;">
                    <div style="display:flex;justify-content:space-between;gap:12px;align-items:center;">
                        <div>
                            <div style="font-weight:700;color:#F5F5F5;">{safe_item_name}</div>
                            <div style="color:{color};font-size:0.92rem;margin-top:4px;">{status}</div>
                        </div>
                        <div style="font-weight:800;color:#F5F5F5;font-size:1.1rem;">{points}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_user_section():
    section_heading("Resume Analysis", "Upload your resume and receive personalized recommendations")

    with st.form("user_details_form"):
        with st.expander("Step 1 — Your details", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                act_name = st.text_input("Full Name *", placeholder="John Doe", key="act_name")
            with c2:
                act_mail = st.text_input("Email Address *", placeholder="john@example.com", key="act_mail")
            with c3:
                act_mob = st.text_input("Mobile Number *", placeholder="+91 98765 43210", key="act_mob")

        with st.expander("Step 2 — Upload your resume", expanded=True):
            pdf_file = st.file_uploader(
                "Choose a PDF file",
                type=["pdf"],
                help="Upload your resume in PDF format",
            )

        analyse_clicked = st.form_submit_button("Analyse My Resume", use_container_width=True)

    if analyse_clicked:
        if not act_name.strip() or not act_mail.strip() or not act_mob.strip():
            st.error("Please fill in all required fields: name, email, and mobile number.")
        elif pdf_file is None:
            st.error("Please upload your resume PDF before clicking Analyse.")
        else:
            try:
                with st.spinner("Analyzing your resume..."):
                    results = build_analysis_results(act_name, act_mail, act_mob, pdf_file)
                results = persist_analysis(results)
                st.session_state.analysis_results = results
                st.session_state.analysis_complete = True
                st.session_state.last_processed_digest = get_file_digest(pdf_file)
            except Exception as error:
                message = str(error)
                if "en_core_web_sm" in message.lower() or "spacy" in message.lower():
                    st.error(f"Error parsing resume: {message}")
                    st.warning("Fix this by running in terminal:\n\npython -m spacy download en_core_web_sm")
                else:
                    st.error(f"Error parsing resume: {message}")
                st.session_state.analysis_complete = False
                st.session_state.analysis_results = None

    if not st.session_state.analysis_complete or not st.session_state.analysis_results:
        return

    results = st.session_state.analysis_results
    st.success(f"Resume uploaded and parsed successfully: {html.escape(results['pdf_name'])}")
    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Candidate", results["name_val"])
    with c2:
        st.metric("Email", results["email_val"])
    with c3:
        st.metric("Phone", results["phone_val"])
    with c4:
        st.metric("Pages", results["pages_val"])

    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.8, 1.1])

    with left:
        section_heading("Resume Preview", "Embedded document preview for quick review")
        show_pdf(results["save_path"])

    with right:
        section_heading("Quick Summary", "Core extracted information")
        safe_name = html.escape(results["name_val"])
        safe_email = html.escape(results["email_val"])
        safe_phone = html.escape(results["phone_val"])
        safe_pages = html.escape(str(results["pages_val"]))
        st.markdown(
            f"""
            <div class="section-card">
                <div style="display:grid;gap:14px;">
                    <div><div class="muted">Name</div><div style="font-weight:700;">{safe_name}</div></div>
                    <div><div class="muted">Email</div><div style="font-weight:700;word-break:break-word;">{safe_email}</div></div>
                    <div><div class="muted">Phone</div><div style="font-weight:700;">{safe_phone}</div></div>
                    <div><div class="muted">Pages</div><div style="font-weight:700;">{safe_pages}</div></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        level_text = {
            "Fresher": "Entry-level profile with foundational resume signals.",
            "Intermediate": "Shows internship or early practical exposure.",
            "Experienced": "Contains stronger work-experience indicators.",
        }
        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="section-card">
                <div class="muted" style="margin-bottom:8px;">Experience level</div>
                <div style="font-size:1.4rem;font-weight:800;">{html.escape(results['cand_level'])}</div>
                <div class="muted" style="margin-top:8px;line-height:1.6;">{html.escape(level_text.get(results['cand_level'], ''))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        section_heading("Current Skills", "Extracted skills from the uploaded resume")
        st_tags(
            label="Skills found",
            text="Detected from your resume",
            value=results["current_skills"][:20],
            key="user_skills",
        )

    with col_b:
        section_heading("Recommended Skills", "Skills that can strengthen your profile further")
        st_tags(
            label="Suggested skills",
            text="Recommended additions",
            value=results["recommended_skills"],
            key="recommended_skills",
        )

    st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
    if results["reco_field"] != "NA":
        st.success(f"Predicted field: {results['reco_field']}")
    else:
        st.warning("This tool currently predicts for Data Science, Web Development, Android, iOS, and UI/UX only.")

    if results["rec_course"]:
        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        course_recommender(results["rec_course"], section_heading)

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
    section_heading("Resume Score", "Section-based scoring to highlight profile completeness")
    render_score_breakdown(results["breakdown"])

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    progress_bar = st.progress(0)
    for i in range(results["resume_score"]):
        progress_bar.progress((i + 1) / 100)
        time.sleep(0.005)
    st.success(f"Your Resume Score: {results['resume_score']}/100")
    st.caption("This score reflects content coverage, not overall writing quality.")

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
    section_heading("Bonus Content", "Extra resources to improve your resume and interview readiness")
    v1, v2 = st.columns(2)
    with v1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### Resume Tips")
        if resume_videos:
            st.video(random.choice(list(resume_videos)))
        else:
            st.info("No resume tip videos available.")
        st.markdown("</div>", unsafe_allow_html=True)
    with v2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### Interview Prep")
        if interview_videos:
            st.video(random.choice(list(interview_videos)))
        else:
            st.info("No interview prep videos available.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    if st.button("Analyze Another Resume", use_container_width=True):
        reset_analysis_state()
        st.rerun()


def render_feedback_section():
    section_heading("Feedback", "Help improve the experience with your input")

    with st.form("feedback_form"):
        c1, c2 = st.columns(2)
        with c1:
            feed_name = st.text_input("Name")
        with c2:
            feed_email = st.text_input("Email")
        feed_score = st.slider("Rate us", 1, 5, 5)
        comments = st.text_area("Comments", placeholder="Share your thoughts...")
        submitted = st.form_submit_button("Submit Feedback", use_container_width=True)

    if submitted:
        timestamp = datetime.datetime.fromtimestamp(time.time()).strftime("%Y-%m-%d_%H:%M:%S")
        insertf_data(feed_name, feed_email, feed_score, comments, timestamp)
        st.success("Thank you for your feedback.")

    plotfeed_data = read_table("user_feedback")
    if plotfeed_data.empty:
        return

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    section_heading("Feedback Analytics", "Visual overview of user ratings and recent comments")
    c1, c2 = st.columns(2)
    with c1:
        try:
            chart_df = plotfeed_data.copy()
            chart_df["feed_score"] = pd.to_numeric(chart_df["feed_score"], errors="coerce")
            chart_df = chart_df.dropna(subset=["feed_score"])
            if chart_df.empty:
                st.info("No valid feedback ratings available yet.")
            else:
                fig = px.pie(
                    chart_df,
                    values="feed_score",
                    names="feed_score",
                    title="User Ratings Distribution",
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#F5F5F5", size=12),
                    title=dict(font=dict(color="#F5F5F5", size=16)),
                    showlegend=True,
                )
                fig.update_traces(textposition="inside", textinfo="percent+label", textfont=dict(color="white", size=11))
                st.plotly_chart(fig, use_container_width=True)
        except Exception as error:
            st.error(f"Unable to render feedback chart: {error}")
    with c2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### Recent Comments")
        visible_columns = [column for column in ["feed_name", "comments"] if column in plotfeed_data.columns]
        if visible_columns:
            st.dataframe(plotfeed_data[visible_columns].tail(5), use_container_width=True)
        else:
            st.info("No comment data available.")
        st.markdown("</div>", unsafe_allow_html=True)


def render_about_section():
    section_heading("About", "Overview of the tool and how it works")
    st.markdown(
        """
        <div class="section-card">
            <h3>What this tool does</h3>
            <p class="muted" style="line-height:1.8;">
                The AI Resume Analyzer parses resumes using NLP, extracts useful signals,
                predicts likely career domains, recommends skills and learning resources,
                and gives a section-based score for resume completeness.
            </p>
            <br>
            <h3>How to use</h3>
            <p class="muted" style="line-height:1.8;">
                Go to the User section, enter your details, upload your PDF resume,
                and click Analyze My Resume. The app will extract data, preview the file,
                score the profile, and suggest improvements.
            </p>
            <br>
            <h3>Tech stack</h3>
            <p class="muted" style="line-height:1.8;">
                Frontend: Streamlit<br>
                Backend: Python<br>
                NLP: spaCy, NLTK<br>
                Database: MySQL with SQLite fallback<br>
                Visualization: Plotly
            </p>
            <br>
            <h3>Admin credentials</h3>
            <p class="muted" style="line-height:1.8;">
                Username: <code>admin</code><br>
                Password: <code>admin@resume-analyzer</code>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_admin_section():
    section_heading("Admin Dashboard", "View platform usage, feedback, and analytics")
    
    with st.form("admin_login_form"):
        c1, c2 = st.columns(2)
        with c1:
            ad_user = st.text_input("Username")
        with c2:
            ad_password = st.text_input("Password", type="password")
        
        login_clicked = st.form_submit_button("Login", use_container_width=True)

    if login_clicked:
        st.session_state.admin_authenticated = ad_user == "admin" and ad_password == "admin@resume-analyzer"
        if not st.session_state.admin_authenticated:
            st.error("Invalid credentials")
        else:
            st.rerun()

    if not st.session_state.admin_authenticated:
        return

    st.success("Welcome, Admin")
    _, db_type = init_connection()
    if db_type == "sqlite":
        st.info("Running on SQLite local database. MySQL not found.")
    elif db_type == "none":
        st.error("No database available.")
        return

    user_data = read_table("user_data")
    feedback_data = read_table("user_feedback")

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Users", len(user_data))
    with m2:
        st.metric("Total Feedback", len(feedback_data))
    with m3:
        avg_score = 0.0
        if not user_data.empty and "resume_score" in user_data.columns:
            avg_score = pd.to_numeric(user_data["resume_score"], errors="coerce").dropna().mean()
            avg_score = 0.0 if pd.isna(avg_score) else float(avg_score)
        st.metric("Avg Resume Score", f"{avg_score:.1f}")
    with m4:
        avg_rating = 0.0
        if not feedback_data.empty and "feed_score" in feedback_data.columns:
            avg_rating = pd.to_numeric(feedback_data["feed_score"], errors="coerce").dropna().mean()
            avg_rating = 0.0 if pd.isna(avg_rating) else float(avg_rating)
        st.metric("Avg Rating", f"{avg_rating:.1f}⭐")

    if not user_data.empty:
        st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
        tabs = st.tabs(["Field Distribution", "User Levels", "Resume Scores", "Geographic"])
        with tabs[0]:
            if "Predicted_Field" in user_data.columns:
                fig = px.pie(user_data, names="Predicted_Field", title="Predicted Field Distribution")
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F5F5F5"))
                st.plotly_chart(fig, use_container_width=True)
        with tabs[1]:
            if "User_level" in user_data.columns:
                level_counts = user_data["User_level"].fillna("Unknown").value_counts().reset_index()
                level_counts.columns = ["User_level", "count"]
                fig = px.bar(level_counts, x="User_level", y="count", title="User Experience Levels")
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F5F5F5"))
                st.plotly_chart(fig, use_container_width=True)
        with tabs[2]:
            if "resume_score" in user_data.columns:
                score_df = user_data.copy()
                score_df["resume_score"] = pd.to_numeric(score_df["resume_score"], errors="coerce")
                score_df = score_df.dropna(subset=["resume_score"])
                if not score_df.empty:
                    fig = px.histogram(score_df, x="resume_score", title="Resume Score Distribution")
                    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F5F5F5"))
                    st.plotly_chart(fig, use_container_width=True)
        with tabs[3]:
            g1, g2 = st.columns(2)
            with g1:
                if "country" in user_data.columns:
                    fig = px.pie(user_data.fillna({"country": "Unknown"}), names="country", title="Users by Country")
                    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F5F5F5"))
                    st.plotly_chart(fig, use_container_width=True)
            with g2:
                if "state" in user_data.columns:
                    fig = px.pie(user_data.fillna({"state": "Unknown"}), names="state", title="Users by State")
                    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#F5F5F5"))
                    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
    table_tabs = st.tabs(["User Data", "Feedback"])
    with table_tabs[0]:
        st.dataframe(user_data, use_container_width=True)
        if not user_data.empty:
            st.markdown(get_csv_download_link(user_data, "User_Data.csv", "Download CSV"), unsafe_allow_html=True)
    with table_tabs[1]:
        st.dataframe(feedback_data, use_container_width=True)