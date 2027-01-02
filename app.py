import streamlit as st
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


st.set_page_config(
    page_title="ExamForge AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "paper" not in st.session_state:
    st.session_state.paper = None


# LOGIN
if not st.session_state.logged_in:
    login_page()
    st.stop()


# MAIN DESIGN
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 10% 10%,
        #242052 0%, transparent 35%),
        radial-gradient(circle at 90% 90%,
        #102d50 0%, transparent 35%),
        #080d1b;
    color: #f8fafc;
}

.main-title {
    font-size: 38px;
    font-weight: 900;
    background: linear-gradient(90deg,#a78bfa,#38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.glass-box {
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 18px;
    padding: 20px;
    margin-bottom: 15px;
    backdrop-filter: blur(15px);
}
</style>
""", unsafe_allow_html=True)


# SIDEBAR
st.sidebar.markdown("## 🎓 ExamForge AI")
st.sidebar.caption("Smart Question Paper Generator")

st.sidebar.success(
    f"Logged in: {st.session_state.get('username', 'Admin')}"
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

if st.sidebar.button("Logout", use_container_width=True):
    logout()


# HEADER
st.markdown(
    '<div class="main-title">EXAMFORGE AI</div>',
    unsafe_allow_html=True
)

st.caption("Intelligent Syllabus Analysis & Question Paper Generation")


# DASHBOARD
if page == "Dashboard":

    stats = get_admin_statistics()
    history = get_paper_history(10)

    render_dashboard(
        analysis=st.session_state.analysis,
        stats=stats,
        history=history
    )


# SYLLABUS ANALYZER
elif page == "Syllabus Analyzer":

    st.header("📚 Syllabus Analyzer")

    uploaded_file = st.file_uploader(
        "Upload your syllabus PDF",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button("Analyze Syllabus", type="primary"):

            try:
                reader = PdfReader(uploaded_file)

                text = ""

                for page_number, pdf_page in enumerate(reader.pages):
                    extracted = pdf_page.extract_text() or ""
                    text += extracted + "\n"

                if not text.strip():
                    st.error(
                        "No readable text found. "
                        "Please upload a text-based PDF."
                    )

                else:
                    analysis = analyze_syllabus(text)

                    st.session_state.analysis = analysis
                    st.session_state.paper = None

                    st.success("Syllabus analyzed successfully!")

            except Exception as error:
                st.error(f"PDF processing error: {error}")

    analysis = st.session_state.analysis

    if analysis:

        st.divider()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Units", analysis["total_units"])
        col2.metric("Detected Topics", analysis["total_topics"])
        col3.metric("Word Count", analysis["word_count"])

        st.subheader("Detected Units")

        for unit in analysis["units"]:
            with st.expander(unit["unit"]):
                st.write(unit["content"])

        st.subheader("Topic Importance Analysis")

        import pandas as pd
        import plotly.express as px

        topic_df = pd.DataFrame(analysis["topics"])

        if not topic_df.empty:

            st.dataframe(
                topic_df,
                use_container_width=True,
                hide_index=True
            )

            fig = px.bar(
                topic_df.head(15),
                x="importance",
                y="topic",
                color="unit",
                orientation="h",
                template="plotly_dark",
                title="Topic Importance Scores"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# QUESTION GENERATOR
elif page == "Question Paper Generator":

    st.header("📝 Question Paper Generator")

    if not st.session_state.analysis:

        st.warning(
            "Please upload and analyze a syllabus first."
        )

    else:

        st.markdown("""
        <div class="glass-box">
            <h3>Automatic Question Generation</h3>
            <p>
            Generate MCQs and descriptive questions
            using the uploaded syllabus.
            </p>
        </div>
        """, unsafe_allow_html=True)

        subject = st.text_input(
            "Subject Name",
            value="Python Programming"
        )

        if st.button(
            "Generate Question Paper",
            type="primary",
            use_container_width=True
        ):

            paper = generate_question_paper(
                st.session_state.analysis
            )

            paper["title"] = "Question Paper Generator"
            paper["subject"] = subject

            st.session_state.paper = paper

            save_paper(
                paper,
                subject=subject
            )

            st.success("Question paper generated!")

        paper = st.session_state.paper

        if paper:

            st.divider()

            st.subheader("UNIT I – MCQs")

            for q in paper["unit_one_mcqs"]:

                st.markdown(
                    f"**Q{q['number']}. {q['question']}**"
                )

                for option_index, option in enumerate(q["options"]):
                    st.write(
                        f"{chr(65 + option_index)}. {option}"
                    )

                with st.expander("View Answer"):
                    st.write(
                        f"Correct answer: "
                        f"{chr(65 + q['answer'])}"
                    )

            st.divider()

            st.subheader("UNIT II – 10 Marks")

            for q in paper["unit_two_questions"]:
                st.markdown(
                    f"**Q{q['number']}. {q['question']}** "
                    f"({q['marks']} marks)"
                )

            st.divider()

            st.subheader("UNIT III – 5 Marks")

            for q in paper["unit_three_questions"]:

                label = (
                    "Optional"
                    if q.get("optional")
                    else "Compulsory"
                )

                st.markdown(
                    f"**Q{q['number']}. {q['question']}** "
                    f"({q['marks']} marks) – {label}"
                )

            pdf_bytes = create_question_pdf(paper)

            st.download_button(
                label="📥 Download Question Paper PDF",
                data=pdf_bytes,
                file_name="ExamForge_Question_Paper.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )


# PREVIOUS PAPERS
elif page == "Previous Papers":

    st.header("📂 Previous Question Papers")

    history = get_paper_history(100)

    if history:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        paper_ids = [
            record["id"] for record in history
        ]

        selected_id = st.selectbox(
            "Select paper ID",
            paper_ids
        )

        if st.button("View Selected Paper"):

            selected_paper = get_paper_by_id(
                selected_id
            )

            if selected_paper:

                st.session_state.paper = selected_paper

                st.success("Previous paper loaded.")

                st.json(selected_paper)

                pdf_bytes = create_question_pdf(
                    selected_paper
                )

                st.download_button(
                    "Download Previous Paper",
                    data=pdf_bytes,
                    file_name=f"ExamForge_Paper_{selected_id}.pdf",
                    mime="application/pdf"
                )

    else:
        st.info("No previous papers available.")


# ADMIN ANALYTICS
elif page == "Admin Analytics":

    st.header("⚙️ Admin Analytics")

    stats = get_admin_statistics()
    history = get_paper_history(100)

    render_dashboard(
        analysis=st.session_state.analysis,
        stats=stats,
        history=history
    )

    st.subheader("System Information")

    st.write("Application: ExamForge AI")
    st.write("Question generation: NLP topic templates")
    st.write("Database: SQLite")
    st.write("PDF extraction: PyPDF")


# ABOUT
elif page == "About":

    st.header("About ExamForge AI")

    st.markdown("""
    <div class="glass-box">
        <h2>🎓 ExamForge AI</h2>
        <p>
        An automated syllabus analysis and question
        paper generation application.
        </p>
        <p><b>Technologies:</b></p>
        <ul>
            <li>Python</li>
            <li>Streamlit</li>
            <li>HTML and CSS</li>
            <li>Scikit-learn NLP</li>
            <li>Plotly</li>
            <li>SQLite</li>
            <li>ReportLab PDF</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
