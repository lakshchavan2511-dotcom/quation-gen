import streamlit as st
from pypdf import PdfReader
from io import BytesIO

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
from dashboard import render_dashboard, load_dashboard_css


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
load_dashboard_css()


# ==========================================
# SESSION STATE
# ==========================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "paper" not in st.session_state:
    st.session_state.paper = None

if "subject" not in st.session_state:
    st.session_state.subject = "General"

if "analysis_filename" not in st.session_state:
    st.session_state.analysis_filename = None


# ==========================================
# GLOBAL DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at 15% 15%,
            rgba(124,58,237,0.22),
            transparent 35%
        ),
        radial-gradient(
            circle at 85% 85%,
            rgba(6,182,212,0.16),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #070B1B,
            #10152D,
            #090D20
        );
}

.main .block-container {
    padding-top: 2rem;
    max-width: 1450px;
}

.glass-panel {
    background: rgba(255,255,255,0.055);
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 20px;
    padding: 24px;
    backdrop-filter: blur(18px);
    box-shadow: 0 12px 35px rgba(0,0,0,0.25);
    margin-bottom: 20px;
}

.hero-heading {
    font-size: 38px;
    font-weight: 850;
    background: linear-gradient(
        90deg,
        #FFFFFF,
        #A78BFA,
        #22D3EE
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-caption {
    color: #A5B4D4;
    font-size: 15px;
    margin-bottom: 20px;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        135deg,
        #7C3AED,
        #2563EB,
        #0891B2
    );
    color: white;
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 12px;
    font-weight: 700;
    padding: 10px 20px;
    box-shadow: 0 5px 20px rgba(79,70,229,0.3);
    transition: 0.25s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-3px);
    border-color: #67E8F9;
    box-shadow: 0 8px 25px rgba(34,211,238,0.3);
    color: white;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #10172D,
        #211B48
    );
    border-right: 1px solid rgba(255,255,255,0.1);
}

</style>
""", unsafe_allow_html=True)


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
    <div style="text-align:center;padding:15px 5px;">
        <div style="font-size:42px;">🎓</div>
        <h2 style="color:white;">ExamForge AI</h2>
        <p style="color:#A5B4D4;">
            Smart Question Paper Generator
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        f"👤 **Welcome, {st.session_state.get('username', 'Admin')}**"
    )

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

    if st.button("🚪 Logout", use_container_width=True):
        logout()
        st.rerun()

    st.caption("ExamForge AI | Version 2.0")


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def show_heading(title, subtitle):

    st.markdown(
        f"""
        <div class="hero-heading">{title}</div>
        <div class="hero-caption">{subtitle}</div>
        """,
        unsafe_allow_html=True
    )


def extract_pdf_text(uploaded_file):

    reader = PdfReader(BytesIO(uploaded_file.getvalue()))

    text_parts = []

    for page in reader.pages:
        text_parts.append(page.extract_text() or "")

    return "\n".join(text_parts)


def display_question_paper(paper):

    st.markdown(
        f"## {paper.get('title', 'ExamForge AI Question Paper')}"
    )

    st.write(f"**Subject:** {paper.get('subject', 'General')}")
    st.write("**Maximum Marks:** 30")
    st.write("**Time:** 1 Hour")

    st.divider()

    st.markdown("### Q.1 Choose the correct alternative. (6 Marks)")

    for index, question in enumerate(
        paper.get("unit_one", []), 1
    ):

        st.markdown(
            f"**{index}. {question.get('question', '')}**"
        )

        options = question.get("options", [])

        for option_index, option in enumerate(options):
            st.write(f"{chr(65 + option_index)}. {option}")

        st.caption("1 Mark")
        st.write("")

    for section, heading in [
        ("unit_two", "Q.2 Answer any ONE. (8 Marks)"),
        ("unit_three", "Q.3 Answer any ONE. (8 Marks)")
    ]:

        st.markdown(f"### {heading}")

        questions = paper.get(section, [])

        for index, question in enumerate(questions):

            if index == 1:
                st.markdown("**OR**")

            st.markdown(
                f"**{question.get('question', '')}**"
            )

            st.caption(
                f"{question.get('marks', 8)} Marks"
            )

    st.markdown("### Q.4 Write short notes on any TWO. (8 Marks)")

    for index, question in enumerate(
        paper.get("q4_short_notes", []), 1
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
        "Your intelligent examination management dashboard"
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
        "Upload your syllabus PDF and extract units and topics"
    )

    st.markdown(
        '<div class="glass-panel">',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Upload syllabus PDF",
        type=["pdf"],
        help="Upload a PDF containing selectable syllabus text."
    )

    subject = st.text_input(
        "Subject Name",
        value="General"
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
                    "Extracting syllabus and analysing topics..."
                ):

                    text = extract_pdf_text(uploaded_file)

                    if not text.strip():
                        raise ValueError(
                            "No selectable text found. "
                            "This PDF may require OCR."
                        )

                    analysis = analyze_syllabus(text)

                    st.session_state.analysis = analysis
                    st.session_state.subject = subject.strip() or "General"
                    st.session_state.analysis_filename = uploaded_file.name
                    st.session_state.paper = None

                st.success("Syllabus analysis completed!")

            except Exception as error:

                st.error(f"Analysis failed: {error}")

    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.analysis:

        analysis = st.session_state.analysis

        st.divider()

        st.subheader("Analysis Results")

        col1, col2, col3 = st.columns(3)

        col1.metric("Units Detected", analysis["total_units"])
        col2.metric("Topics Extracted", analysis["total_topics"])
        col3.metric("Total Words", analysis["word_count"])

        st.subheader("Unit Details")

        for unit in analysis["units"]:

            with st.expander(
                f"{unit['unit']} - {unit['title']}"
            ):

                st.write(unit["content"])

        st.subheader("Important Topics")

        import pandas as pd

        topic_df = pd.DataFrame(analysis["topics"])

        st.dataframe(
            topic_df,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# QUESTION PAPER GENERATOR
# ==========================================

elif page == "Question Paper Generator":

    show_heading(
        "🧠 Question Paper Generator",
        "Generate a question paper using your analysed syllabus"
    )

    if not st.session_state.analysis:

        st.warning(
            "Please analyse a syllabus PDF before generating a paper."
        )

        st.info("Open Syllabus Analyzer from the sidebar.")

    else:

        st.markdown(
            '<div class="glass-panel">',
            unsafe_allow_html=True
        )

        subject = st.text_input(
            "Subject",
            value=st.session_state.subject,
            key="generator_subject"
        )

        st.info(
            "Selected pattern: 30 Marks | "
            "6 MCQs + Q2 + Q3 + Q4"
        )

        if st.button(
            "🚀 Generate Question Paper",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Generating your question paper..."
                ):

                    paper = generate_question_paper(
                        st.session_state.analysis,
                        subject=subject
                    )

                    paper["subject"] = subject
                    paper["total_units"] = (
                        st.session_state.analysis["total_units"]
                    )

                    paper_id = save_paper(
                        paper,
                        subject=subject
                    )

                    st.session_state.paper = paper
                    st.session_state.generated_paper_id = paper_id

                st.success(
                    f"Question paper generated! Paper ID: {paper_id}"
                )

            except Exception as error:

                st.error(
                    f"Question generation failed: {error}"
                )

        st.markdown("</div>", unsafe_allow_html=True)

        if st.session_state.paper:

            st.divider()

            display_question_paper(
                st.session_state.paper
            )

            pdf_data = create_question_pdf(
                st.session_state.paper
            )

            st.download_button(
                label="📥 Download Question Paper PDF",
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
        "View and download previously generated question papers"
    )

    history = get_paper_history(100)

    if not history:

        st.info("No previous papers available.")

    else:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        paper_ids = [
            item["id"] for item in history
        ]

        selected_id = st.selectbox(
            "Select Paper ID",
            paper_ids
        )

        if st.button(
            "View Selected Paper",
            use_container_width=True
        ):

            selected_paper = get_paper_by_id(
                selected_id
            )

            if selected_paper:

                st.session_state.paper = selected_paper
                st.success("Paper loaded successfully.")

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
        "Question paper generation statistics and insights"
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

    ExamForge AI is a syllabus-based question paper
    generation platform.

    ### Main Features

    - PDF syllabus extraction
    - Unit and topic detection
    - Topic importance analysis
    - Automatic question paper generation
    - 30-mark sample examination pattern
    - PDF question paper export
    - Previous paper history
    - Admin analytics dashboard
    - Premium glassmorphism interface

    ### Technology Stack

    - Python
    - Streamlit
    - NLP and TF-IDF
    - Scikit-learn
    - SQLite
    - Plotly
    - ReportLab

    **Note:** Current question generation uses topic-based
    templates and random selection. It is not a verified
    prediction of actual examination questions.

    </div>
    """, unsafe_allow_html=True)


# ==========================================
# END
# ==========================================
