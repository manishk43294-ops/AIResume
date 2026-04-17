import streamlit as st

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

from sections import (
    initialize_session_state,
    render_about_section,
    render_admin_section,
    render_feedback_section,
    render_sidebar,
    render_user_section,
)
from ui import close_shell, inject_theme, open_shell, render_hero


def main():
    initialize_session_state()
    inject_theme()
    render_hero()
    choice = render_sidebar()

    open_shell()
    if choice == "👤 User":
        render_user_section()
    elif choice == "💬 Feedback":
        render_feedback_section()
    elif choice == "ℹ️ About":
        render_about_section()
    elif choice == "🔐 Admin":
        render_admin_section()
    close_shell()

    st.markdown(
        """
        <div class="footer">
            © 2026 AI Resume Analyzer · Built with Streamlit and designed with a modern dark UI.
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()