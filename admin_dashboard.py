"""Password-protected administrative analytics for ExamForge AI."""
import os
import pandas as pd
import streamlit as st
from database import get_paper_history
from ui import apply_glass_theme, render_hero


def render_admin_dashboard():
    apply_glass_theme()
    render_hero()
    st.header("🛡️ Admin Control Panel")
    expected = os.getenv("EXAMFORGE_ADMIN_PASSWORD", "")
    if not expected:
        st.warning("Admin access is disabled. Set EXAMFORGE_ADMIN_PASSWORD in your deployment secrets to enable this panel.")
        return
    if not st.session_state.get("examforge_admin_authenticated", False):
        with st.form("admin_login"):
            password = st.text_input("Admin password", type="password")
            submitted = st.form_submit_button("Sign in")
        if submitted:
            if password == expected:
                st.session_state.examforge_admin_authenticated = True
                st.rerun()
            st.error("Incorrect password.")
        return

    if st.button("Sign out", key="admin_signout"):
        st.session_state.examforge_admin_authenticated = False
        st.rerun()

    history = get_paper_history()
    total_papers = len(history)
    total_questions = sum(len(p.get("questions", [])) for p in history)
    c1, c2, c3 = st.columns(3)
    c1.metric("Saved papers", total_papers)
    c2.metric("Questions in archive", total_questions)
    c3.metric("Average questions / paper", round(total_questions / total_papers, 1) if total_papers else 0)

    st.subheader("Paper activity")
    if not history:
        st.info("No saved papers are available yet.")
        return
    df = pd.DataFrame([{
        "Paper ID": p["id"], "Syllabus": p.get("title", "Untitled"),
        "Created": p.get("created_at", ""), "Questions": len(p.get("questions", [])),
        "Total Marks": sum(int(q.get("Marks", 0)) for q in p.get("questions", []))
    } for p in history])
    search = st.text_input("Search by syllabus filename")
    if search:
        df = df[df["Syllabus"].str.contains(search, case=False, na=False)]
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Export paper activity (CSV)", df.to_csv(index=False).encode("utf-8"),
                       "examforge_admin_activity.csv", "text/csv")
    st.subheader("Question distribution")
    rows = []
    for p in history:
        for q in p.get("questions", []):
            rows.append({"Unit": q.get("Unit", "General"), "Marks": q.get("Marks", 0)})
    if rows:
        stats = pd.DataFrame(rows)
        st.bar_chart(stats.groupby("Unit").size(), x_label="Unit", y_label="Questions")
        st.bar_chart(stats.groupby("Marks").size(), x_label="Marks per question", y_label="Question count")
