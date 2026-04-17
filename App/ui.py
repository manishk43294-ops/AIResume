import html

import streamlit as st


def inject_theme():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --bg: #0a0a0a;
            --bg-2: #111111;
            --panel: rgba(255,255,255,0.055);
            --border: rgba(255,255,255,0.10);
            --text: #f5f5f5;
            --muted: #a1a1aa;
            --accent: #10a37f;
            --accent-2: #19c39a;
            --accent-soft: rgba(16,163,127,0.16);
            --radius-xl: 28px;
            --radius-lg: 22px;
            --shadow-xl: 0 20px 60px rgba(0,0,0,0.35);
            --shadow-lg: 0 10px 30px rgba(0,0,0,0.24);
        }

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at top center, rgba(16,163,127,0.10), transparent 24%),
                radial-gradient(circle at 80% 10%, rgba(255,255,255,0.05), transparent 18%),
                linear-gradient(180deg, var(--bg) 0%, var(--bg-2) 100%);
            color: var(--text);
        }

        .block-container {
            max-width: 1320px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3, h4, h5, h6 {
            color: var(--text) !important;
            letter-spacing: -0.03em;
            line-height: 1.08;
        }

        p, span, label, li, div {
            color: var(--text);
        }

        .hero-wrap {
            text-align: center;
            padding: 1rem 0 2rem 0;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 8px 14px;
            border-radius: 999px;
            background: rgba(255,255,255,0.05);
            border: 1px solid var(--border);
            color: var(--muted) !important;
            font-size: 0.9rem;
            margin-bottom: 18px;
            backdrop-filter: blur(12px);
        }

        .hero-title {
            font-size: clamp(2.8rem, 5vw, 4.8rem);
            font-weight: 800;
            margin: 0;
            letter-spacing: -0.05em;
            color: var(--text) !important;
        }

        .hero-subtitle {
            max-width: 780px;
            margin: 16px auto 0 auto;
            color: var(--muted) !important;
            font-size: 1.08rem;
            line-height: 1.75;
        }

        .main-shell {
            background: linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.03));
            border: 1px solid var(--border);
            border-radius: var(--radius-xl);
            padding: 28px;
            backdrop-filter: blur(18px);
            box-shadow: var(--shadow-xl);
        }

        .section-card {
            background: linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.03));
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 22px;
            box-shadow: var(--shadow-lg);
        }

        .mini-card {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 20px;
            padding: 18px;
            height: 100%;
        }

        .muted {
            color: var(--muted) !important;
        }

        .section-title {
            font-size: 1.4rem;
            font-weight: 700;
            margin-bottom: 6px;
            color: var(--text) !important;
        }

        .section-subtitle {
            color: var(--muted) !important;
            margin-bottom: 18px;
            font-size: 0.98rem;
        }

        [data-testid="stSidebar"] {
            background: rgba(12,12,12,0.90);
            border-right: 1px solid rgba(255,255,255,0.08);
        }

        [data-testid="stSidebar"] * {
            color: var(--text) !important;
        }

        .stButton > button {
            border: none !important;
            border-radius: 16px !important;
            padding: 0.9rem 1.2rem !important;
            font-weight: 700 !important;
            background: linear-gradient(180deg, var(--accent) 0%, #0f8b6f 100%) !important;
            color: white !important;
            box-shadow: 0 10px 28px rgba(16,163,127,0.26) !important;
            transition: all 0.22s ease !important;
        }

        .stButton > button:hover {
            background: linear-gradient(180deg, var(--accent-2) 0%, var(--accent) 100%) !important;
            transform: translateY(-1px);
            box-shadow: 0 14px 34px rgba(16,163,127,0.30) !important;
        }

        .stButton > button:focus {
            box-shadow: 0 0 0 4px var(--accent-soft) !important;
        }

        .stTextInput input,
        .stPasswordInput input,
        .stTextArea textarea,
        .stNumberInput input {
            background: rgba(255,255,255,0.05) !important;
            color: var(--text) !important;
            border: 1px solid rgba(255,255,255,0.10) !important;
            border-radius: 16px !important;
            padding: 0.85rem 1rem !important;
        }

        .stTextInput input:focus,
        .stPasswordInput input:focus,
        .stTextArea textarea:focus,
        .stNumberInput input:focus {
            border-color: rgba(16,163,127,0.75) !important;
            box-shadow: 0 0 0 4px var(--accent-soft) !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            background: linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.03));
            border: 1px dashed rgba(255,255,255,0.18) !important;
            border-radius: 20px !important;
            padding: 20px !important;
        }

        [data-testid="stExpander"] {
            background: rgba(255,255,255,0.03);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px !important;
            overflow: hidden;
        }

        [data-testid="stExpander"] summary {
            padding: 1rem 1rem;
            font-weight: 700;
            color: var(--text) !important;
            background: rgba(255,255,255,0.02);
        }

        [data-testid="stMetric"] {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            padding: 18px;
        }

        [data-testid="stMetricLabel"] {
            color: var(--muted) !important;
        }

        [data-testid="stMetricValue"] {
            color: var(--text) !important;
            font-weight: 800 !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            margin-bottom: 8px;
        }

        .stTabs [data-baseweb="tab"] {
            height: 46px;
            border-radius: 12px;
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.06);
            color: var(--muted) !important;
            padding: 0 16px;
        }

        .stTabs [aria-selected="true"] {
            background: rgba(255,255,255,0.09) !important;
            color: var(--text) !important;
            border-color: rgba(255,255,255,0.12) !important;
        }

        .stProgress > div > div > div > div {
            background: linear-gradient(90deg, var(--accent), var(--accent-2)) !important;
            border-radius: 999px;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            overflow: hidden;
        }

        iframe {
            border-radius: 18px !important;
            border: 1px solid rgba(255,255,255,0.08) !important;
            background: #111 !important;
        }

        .stAlert {
            border-radius: 16px !important;
            border: 1px solid rgba(255,255,255,0.08) !important;
        }

        .footer {
            text-align: center;
            padding: 28px 0 8px 0;
            color: var(--muted) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero():
    st.markdown(
        """
        <div class="hero-wrap">
            <div class="hero-badge">✦ AI-powered career insights</div>
            <h1 class="hero-title">AI Resume Analyzer</h1>
            <p class="hero-subtitle">
                Upload your resume, discover strengths, identify gaps, and get smarter recommendations
                in a clean, premium, and modern interface.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def open_shell():
    st.markdown('<div class="main-shell">', unsafe_allow_html=True)


def close_shell():
    st.markdown("</div>", unsafe_allow_html=True)


def section_heading(title: str, subtitle: str = ""):
    st.markdown(
        f"""
        <div style="margin-bottom:16px;">
            <div class="section-title">{html.escape(str(title))}</div>
            <div class="section-subtitle">{html.escape(str(subtitle))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )