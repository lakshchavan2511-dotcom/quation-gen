import streamlit as st
from pathlib import Path
from io import BytesIO
import pandas as pd

from pypdf import PdfReader

from analyzer import analyze_syllabus
from question_generator import generate_question_paper
from pdf_export import create_question_pdf

from database import (
    initialize_database,
    save_paper,
    get_paper_history,
    get_paper_by_id,
    get_admin_statistics
)

from auth import login_page, logout
from dashboard import render_dashboard


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ExamForge AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()


# ==========================================
# LOAD EXTERNAL GLASS UI
# ==========================================

def load_custom_style():

    style_path = Path(__file__).parent / "custom_style.html"

    if style_path.exists():

        css_html = style_path.read_text(
            encoding="utf-8"
        )

        st.markdown(
            css_html,
            unsafe_allow_html=True
        )

    else:

        st.warning(
            "custom_style.html not found. "
            "Please add it to the GitHub repository root."
        )


load_custom_style()


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "logged_in": False,
    "analysis": None,
    "paper": None,
    "subject": "General",
    "analysis_filename": None,
    "generated_paper_id": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# LOGIN
# ==========================================

if not st.session_state.logged_in:

    login_page()
    st.stop()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="
        text-align:center;
        padding:20px 5px;
    ">

        <div style="font-size:48px;">🎓</div>

        <h2 style="color:#FFFFFF;">
            ExamForge AI
        </h2>

        <p style="
            color:#A5B4D4;
            font-size:13px;
        ">
            Intelligent Examination Platform
        </p>

    </div>
    """, unsafe_allow_html=True)

    st.divider()

    username = st.session_state.get(
        "username",
        "Admin"
    )

    st.markdown(f"👤 **Welcome, {username}**")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Syllabus Analyzer",
            "Question Paper Generator",
            "Previous Papers",
            "Admin Analytics",
            "About"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):

        logout()
        st.rerun()

    st.caption("EXAMFORGE AI • Version 2.1")


# ==========================================
# COMMON FUNCTIONS
# ==========================================

def show_heading(title, subtitle):

    st.markdown(
        f"""
        <div style="padding:10px 0 20px 0;">

            <h1 style="
                font-size:36px;
                font-weight:850;
                margin-bottom:5px;
            ">
                {title}
            </h1>

            <p style="
                color:#A5B4D4;
                font-size:15px;
            ">
                {subtitle}
            </p>

        </div>
        """,
        unsafe_allow_html=True
    )


def extract_pdf_text(uploaded_file):

    reader = PdfReader(
        BytesIO(uploaded_file.getvalue())
    )

    pages = []

    for page in reader.pages:

        pages.append(
            page.extract_text() or ""
        )

    return "\n".join(pages)


def display_question_paper(paper):

    st.markdown(
        f"## {paper.get('title', 'ExamForge AI Question Paper')}"
    )

    st.write(
        f"**Subject:** {paper.get('subject', 'General')}"
    )

    st.write("**Maximum Marks:** 30")
    st.write("**Time:** 1 Hour")

    st.divider()

    # Q1 MCQs

    st.markdown(
        "### Q.1 Choose the correct alternative. (6 Marks)"
    )

    for index, question in enumerate(
        paper.get("unit_one", [])[:6],
        1
    ):

        st.markdown(
            f"**{index}. {question.get('question', '')}**"
        )

        for option_index, option in enumerate(
            question.get("options", [])
        ):

            st.write(
                f"{chr(65 + option_index)}. {option}"
            )

        st.caption("1 Mark")

    # Q2 and Q3

    sections = [
        (
            "unit_two",
            "Q.2 Answer any ONE. (8 Marks)"
        ),
        (
            "unit_three",
            "Q.3 Answer any ONE. (8 Marks)"
        )
    ]

    for section_key, heading in sections:

        st.markdown(f"### {heading}")

        questions = paper.get(
            section_key,
            []
        )

        for index, question in enumerate(
            questions[:2]
        ):

            if index == 1:
                st.markdown("**OR**")

            st.markdown(
                f"**{question.get('question', '')}**"
            )

            st.caption(
                f"{question.get('marks', 8)} Marks"
            )

    # Q4

    st.markdown(
        "### Q.4 Write short notes on any TWO. (8 Marks)"
    )

    for index, question in enumerate(
        paper.get("q4_short_notes", [])[:3],
        1
    ):

        st.markdown(
            f"**{index}. {question.get('question', '')}**"
        )

        st.caption("4 Marks")


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    show_heading(
        "🎓 ExamForge AI",
        "Your intelligent examination dashboard"
    )

    render_dashboard(
        analysis=st.session_state.analysis,
        stats=get_admin_statistics(),
        history=get_paper_history(10)
    )


# ==========================================
# SYLLABUS ANALYZER
# ==========================================

elif page == "Syllabus Analyzer":

    show_heading(
        "📚 Syllabus Analyzer",
        "Upload and analyse your syllabus automatically"
    )

    with st.container(border=True):

        subject = st.text_input(
            "Subject Name",
            value=st.session_state.subject
        )

        uploaded_file = st.file_uploader(
            "Upload syllabus PDF",
            type=["pdf"]
        )

        if uploaded_file:

            st.success(
                f"Uploaded: {uploaded_file.name}"
            )

            if st.button(
                "✨ Analyze Syllabus",
                use_container_width=True
            ):

                try:

                    with st.spinner(
                        "Analysing syllabus..."
                    ):

                        text = extract_pdf_text(
                            uploaded_file
                        )

                        if not text.strip():

                            raise ValueError(
                                "No readable PDF text found. "
                                "Scanned PDFs require OCR."
                            )

                        analysis = analyze_syllabus(text)

                        st.session_state.analysis = analysis

                        st.session_state.subject = (
                            subject.strip() or "General"
                        )

                        st.session_state.analysis_filename = (
                            uploaded_file.name
                        )

                        st.session_state.paper = None

                    st.success(
                        "Syllabus analysis completed!"
                    )

                except Exception as error:

                    st.error(
                        f"Analysis failed: {error}"
                    )

    if st.session_state.analysis:

        analysis = st.session_state.analysis

        st.divider()

        st.subheader("📊 Analysis Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Units",
            analysis.get("total_units", 0)
        )

        col2.metric(
            "Topics",
            analysis.get("total_topics", 0)
        )

        col3.metric(
            "Words",
            analysis.get("word_count", 0)
        )

        st.subheader("Unit Details")

        for unit in analysis.get("units", []):

            with st.expander(
                f"{unit['unit']} - {unit['title']}"
            ):

                st.write(
                    unit.get("content", "")
                )

        st.subheader("Extracted Topics")

        st.dataframe(
            pd.DataFrame(
                analysis.get("topics", [])
            ),
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# QUESTION PAPER GENERATOR
# ==========================================

elif page == "Question Paper Generator":

    show_heading(
        "🧠 Question Paper Generator",
        "Create a 30-mark question paper from your syllabus"
    )

    if not st.session_state.analysis:

        st.warning(
            "Please upload and analyse your syllabus first."
        )

    else:

        subject = st.text_input(
            "Subject",
            value=st.session_state.subject,
            key="generator_subject"
        )

        st.markdown("""
        **Selected examination pattern**

        - Q1: 6 MCQs × 1 mark
        - Q2: 8 marks with OR
        - Q3: 8 marks with OR
        - Q4: 3 short notes, attempt any 2
        - Total: 30 marks
        """)

        if st.button(
            "🚀 Generate Question Paper",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Generating question paper..."
                ):

                    paper = generate_question_paper(
                        st.session_state.analysis,
                        subject=subject
                    )

                    paper["subject"] = subject

                    paper["total_units"] = (
                        st.session_state.analysis.get(
                            "total_units",
                            0
                        )
                    )

                    paper_id = save_paper(
                        paper,
                        subject
                    )

                    st.session_state.paper = paper

                    st.session_state.generated_paper_id = (
                        paper_id
                    )

                st.success(
                    f"Paper generated successfully! ID: {paper_id}"
                )

            except Exception as error:

                st.error(
                    f"Generation failed: {error}"
                )

        if st.session_state.paper:

            st.divider()

            display_question_paper(
                st.session_state.paper
            )

            pdf_data = create_question_pdf(
                st.session_state.paper
            )

            st.download_button(
                "📥 Download Question Paper PDF",
                data=pdf_data,
                file_name="ExamForge_AI_Question_Paper.pdf",
                mime="application/pdf",
                use_container_width=True
            )


# ==========================================
# PREVIOUS PAPERS
# ==========================================

elif page == "Previous Papers":

    show_heading(
        "📄 Previous Papers",
        "Your saved question paper collection"
    )

    history = get_paper_history(100)

    if not history:

        st.info("No saved papers found.")

    else:

        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True,
            hide_index=True
        )

        paper_ids = [
            item["id"]
            for item in history
        ]

        selected_id = st.selectbox(
            "Select Paper ID",
            paper_ids
        )

        if st.button(
            "View Selected Paper"
        ):

            selected_paper = get_paper_by_id(
                selected_id
            )

            if selected_paper:

                st.session_state.paper = selected_paper

        if st.session_state.paper:

            st.divider()

            display_question_paper(
                st.session_state.paper
            )

            pdf_data = create_question_pdf(
                st.session_state.paper
            )

            st.download_button(
                "📥 Download Selected Paper",
                data=pdf_data,
                file_name=f"ExamForge_Paper_{selected_id}.pdf",
                mime="application/pdf"
            )


# ==========================================
# ADMIN ANALYTICS
# ==========================================

elif page == "Admin Analytics":

    show_heading(
        "📊 Admin Analytics",
        "Platform statistics and performance"
    )

    render_dashboard(
        analysis=st.session_state.analysis,
        stats=get_admin_statistics(),
        history=get_paper_history(100)
    )


# ==========================================
# ABOUT
# ==========================================

elif page == "About":

    show_heading(
        "ℹ️ About ExamForge AI",
        "Smart Question Paper Generator"
    )

    st.markdown("""
    <div class="glass-panel">

    ## 🎓 ExamForge AI

    A syllabus-based question paper generation platform.

    ### Features

    - PDF syllabus extraction
    - Automatic unit and topic analysis
    - TF-IDF topic importance scoring
    - Question paper generation
    - 30-mark examination pattern
    - PDF export
    - Previous paper history
    - Dashboard analytics
    - Premium glass user interface

    ### Technologies

    Python, Streamlit, NLP, Scikit-learn,
    SQLite, Plotly and ReportLab.

    **Note:** The current question generator uses
    topic-based templates and random selection.
    It does not guarantee actual exam predictions.

    </div>
    """, unsafe_allow_html=True)


# ==========================================
# END OF APPLICATION
# ==========================================
