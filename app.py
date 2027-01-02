import json
from datetime import datetime

import streamlit as st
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
from dashboard import load_dashboard_css, render_dashboard


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ExamForge AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()
load_dashboard_css()


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    login_page()
    st.stop()


# --------------------------------------------------
# SESSION DEFAULTS
# --------------------------------------------------

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "generated_paper" not in st.session_state:
    st.session_state.generated_paper = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🎓 ExamForge AI")

st.sidebar.caption(
    "Smart Question Paper Generator"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Syllabus Analyzer",
        "Question Paper Generator",
        "Previous Papers",
        "Admin Analytics",
        "About"
    ]
)

st.sidebar.divider()

st.sidebar.success("Login successful")

if st.sidebar.button("Logout", use_container_width=True):
    logout()
    st.rerun()


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("🎓 ExamForge AI Dashboard")

    st.write(
        "Generate college-style examination papers "
        "from your uploaded syllabus."
    )

    history = get_paper_history(limit=100)
    stats = get_admin_statistics()

    render_dashboard(
        analysis=st.session_state.analysis,
        stats=stats,
        history=history
    )

    st.info(
        "Current examination pattern: "
        "6 MCQs + Q2 8 marks + Q3 8 marks "
        "+ Q4 8 marks = 30 marks."
    )


# --------------------------------------------------
# SYLLABUS ANALYZER
# --------------------------------------------------

elif page == "Syllabus Analyzer":

    st.title("📚 Syllabus Analyzer")

    st.write(
        "Upload a text-based syllabus PDF to extract "
        "units and important topics."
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
            "Analyze Syllabus",
            type="primary"
        ):

            try:
                reader = PdfReader(uploaded_file)

                extracted_text = ""

                for page_number, pdf_page in enumerate(
                    reader.pages, start=1
                ):
                    extracted_text += (
                        pdf_page.extract_text() or ""
                    ) + "\n"

                if not extracted_text.strip():
                    st.error(
                        "No readable text found. "
                        "Please upload a text-based PDF."
                    )
                else:

                    with st.spinner(
                        "Analyzing syllabus..."
                    ):

                        analysis = analyze_syllabus(
                            extracted_text
                        )

                    st.session_state.analysis = analysis
                    st.success("Syllabus analyzed successfully!")

            except Exception as error:
                st.error(
                    f"Analysis failed: {error}"
                )

    analysis = st.session_state.analysis

    if analysis:

        st.divider()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Units",
            analysis["total_units"]
        )

        col2.metric(
            "Total Topics",
            analysis["total_topics"]
        )

        col3.metric(
            "Word Count",
            analysis["word_count"]
        )

        st.subheader("Extracted Units")

        for unit in analysis["units"]:

            with st.expander(
                f"{unit['unit']} - {unit['title']}"
            ):

                st.write(unit["content"])

        st.subheader("Topic Importance")

        topic_df = pd.DataFrame(
            analysis["topics"]
        )

        st.dataframe(
            topic_df,
            use_container_width=True
        )

        if not topic_df.empty:
            st.bar_chart(
                topic_df.set_index("topic")["importance"]
            )


# --------------------------------------------------
# QUESTION PAPER GENERATOR
# --------------------------------------------------

elif page == "Question Paper Generator":

    st.title("📝 Question Paper Generator")

    st.write(
        "Generate a 30-mark examination paper "
        "using your uploaded syllabus."
    )

    analysis = st.session_state.analysis

    if not analysis:

        st.warning(
            "Please go to Syllabus Analyzer and "
            "upload and analyze a syllabus first."
        )

    else:

        subject = st.text_input(
            "Enter Subject Name",
            value="Computer Fundamentals"
        )

        st.markdown(
            """
            **Selected Examination Pattern**

            - Q1: Six MCQs (6 marks)
            - Q2: Descriptive question with OR (8 marks)
            - Q3: Descriptive question with OR (8 marks)
            - Q4: Three short notes, attempt any two (8 marks)
            """
        )

        if st.button(
            "🚀 Generate Question Paper",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Generating question paper..."
                ):

                    paper = generate_question_paper(
                        analysis,
                        subject=subject
                    )

                    paper_id = save_paper(
                        paper,
                        subject=subject
                    )

                    st.session_state.generated_paper = paper
                    st.session_state.generated_paper_id = paper_id

                st.success(
                    "Question paper generated successfully!"
                )

            except Exception as error:

                st.error(
                    f"Generation failed: {error}"
                )

        paper = st.session_state.generated_paper

        if paper:

            st.divider()

            st.header(
                "ExamForge AI - Generated Question Paper"
            )

            st.subheader(
                f"Subject: {paper.get('subject', subject)}"
            )

            st.caption(
                "Maximum Marks: 30 | Time: 01 Hour"
            )

            # Q1
            st.markdown(
                "### Q.1 Attempt the following MCQs. (06)"
            )

            for index, question in enumerate(
                paper["unit_one"], start=1
            ):

                st.markdown(
                    f"**{index}. {question['question']}**"
                )

                selected = st.radio(
                    "Select your answer",
                    question["options"],
                    index=None,
                    key=f"mcq_{index}",
                    label_visibility="collapsed"
                )

                with st.expander("Show correct answer"):
                    st.success(
                        question["answer_text"]
                    )

                st.divider()

            # Q2
            st.markdown(
                "### Q.2 Answer the following question. (08)"
            )

            q2 = paper["unit_two"]

            if q2:
                st.write(
                    "**Main question:** "
                    + q2[0]["question"]
                )

            if len(q2) > 1:
                st.markdown("**OR**")
                st.write(q2[1]["question"])

            # Q3
            st.markdown(
                "### Q.3 Answer the following question. (08)"
            )

            q3 = paper["unit_three"]

            if q3:
                st.write(
                    "**Main question:** "
                    + q3[0]["question"]
                )

            if len(q3) > 1:
                st.markdown("**OR**")
                st.write(q3[1]["question"])

            # Q4
            st.markdown(
                "### Q.4 Write short notes on any TWO. (08)"
            )

            for index, question in enumerate(
                paper["q4_short_notes"]
            ):

                st.write(
                    f"**{chr(97 + index)}.** "
                    f"{question['question']} "
                    f"({question['marks']} marks)"
                )

            st.divider()

            st.subheader("Question Paper Statistics")

            stats = paper["statistics"]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Marks",
                stats["total_marks"]
            )

            col2.metric(
                "MCQs",
                stats["mcq_count"]
            )

            col3.metric(
                "Total Questions",
                stats["total_questions"]
            )

            # PDF DOWNLOAD
            pdf_data = create_question_pdf(paper)

            st.download_button(
                label="📥 Download Question Paper PDF",
                data=pdf_data,
                file_name="ExamForge_Question_Paper.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            st.download_button(
                label="📄 Download Question Paper JSON",
                data=json.dumps(
                    paper,
                    indent=4
                ),
                file_name="ExamForge_Question_Paper.json",
                mime="application/json",
                use_container_width=True
            )


# --------------------------------------------------
# PREVIOUS PAPERS
# --------------------------------------------------

elif page == "Previous Papers":

    st.title("📂 Previous Question Papers")

    history = get_paper_history(limit=100)

    if not history:

        st.info(
            "No question papers have been generated yet."
        )

    else:

        history_df = pd.DataFrame(history)

        st.dataframe(
            history_df,
            use_container_width=True
        )

        paper_ids = [
            item["id"] for item in history
        ]

        selected_id = st.selectbox(
            "Select Paper ID",
            paper_ids
        )

        if st.button("View Selected Paper"):

            saved_paper = get_paper_by_id(
                selected_id
            )

            if saved_paper:

                if isinstance(saved_paper, dict):
                    st.json(saved_paper)

                    pdf_data = create_question_pdf(
                        saved_paper
                    )

                    st.download_button(
                        "Download Selected Paper PDF",
                        data=pdf_data,
                        file_name=f"ExamForge_{selected_id}.pdf",
                        mime="application/pdf"
                    )

                else:
                    st.warning(
                        "Saved paper data could not be loaded."
                    )


# --------------------------------------------------
# ADMIN ANALYTICS
# --------------------------------------------------

elif page == "Admin Analytics":

    st.title("📊 Admin Analytics")

    stats = get_admin_statistics()

    history = get_paper_history(limit=100)

    render_dashboard(
        analysis=st.session_state.analysis,
        stats=stats,
        history=history
    )


# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.title("About ExamForge AI")

    st.write(
        """
        ExamForge AI is a syllabus-based question paper
        generation application.

        Main features:

        - PDF syllabus extraction
        - Unit and topic analysis
        - Topic-based question generation
        - Deogiri-style 30-mark examination pattern
        - PDF question paper export
        - Previous paper history
        - Admin analytics

        Technology:

        - Python
        - Streamlit
        - Scikit-learn
        - PyPDF
        - SQLite
        - ReportLab
        - Plotly
        """
    )

    st.warning(
        "Generated questions are practice suggestions. "
        "They are not guaranteed examination predictions."
    )
