import streamlit as st
import pandas as pd
import plotly.express as px
from ui import apply_glass_theme, render_hero

from pypdf import PdfReader

from analyzer import analyze_syllabus
from question_generator import (
    generate_questions,
    calculate_question_weightage
)
from pdf_export import create_question_pdf
from database import (
    initialize_database,
    save_paper,
    get_paper_history
)


# PAGE CONFIGURATION

st.set_page_config(
    page_title="ExamForge AI",
    page_icon="🎓",
    layout="wide"
)

apply_glass_theme()


# CUSTOM DESIGN

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background: #111a30;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #a78bfa;
}

.subtitle {
    color: #94a3b8;
    font-size: 16px;
}

div.stButton > button {
    background: linear-gradient(90deg,#7c3aed,#2563eb);
    color: white;
    border-radius: 10px;
    font-weight: 700;
    border: none;
    padding: 10px;
}

</style>
""", unsafe_allow_html=True)


# INITIALIZE DATABASE

initialize_database()


# SESSION STATE

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "questions" not in st.session_state:
    st.session_state.questions = []

if "syllabus_name" not in st.session_state:
    st.session_state.syllabus_name = ""


# PDF READER

def read_pdf(uploaded_file):

    reader = PdfReader(uploaded_file)

    pages = []

    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return "\n".join(pages)


# HEADER

render_hero()

st.markdown(
    '<div class="main-title">🎓 ExamForge AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent Syllabus Analysis and Question Generation'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# SIDEBAR

st.sidebar.title("⚙️ Control Center")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Syllabus Analyzer",
        "Question Generator",
        "Question History",
        "About Project"
    ]
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.header("📊 Analytics Dashboard")

    analysis = st.session_state.analysis
    questions = st.session_state.questions

    if analysis:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Units",
            analysis["total_units"]
        )

        c2.metric(
            "Total Topics",
            analysis["total_topics"]
        )

        c3.metric(
            "Words Analyzed",
            analysis["total_words"]
        )

        c4.metric(
            "Questions Generated",
            len(questions)
        )

        st.divider()

        if analysis["topics"]:

            df = pd.DataFrame(analysis["topics"])

            left, right = st.columns(2)

            with left:

                st.subheader("🔥 Important Topics")

                fig = px.bar(
                    df.head(10),
                    x="importance",
                    y="topic",
                    orientation="h",
                    color="importance",
                    title="Topic Importance",
                    color_continuous_scale="Purples"
                )

                fig.update_layout(
                    template="plotly_dark",
                    yaxis={
                        "categoryorder": "total ascending"
                    }
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with right:

                st.subheader("📚 Unit Distribution")

                unit_data = []

                for unit in analysis["units"]:

                    count = sum(
                        1 for item in analysis["topics"]
                        if item["unit"] == unit
                    )

                    unit_data.append({
                        "Unit": unit,
                        "Topics": count
                    })

                unit_df = pd.DataFrame(unit_data)

                fig = px.pie(
                    unit_df,
                    names="Unit",
                    values="Topics",
                    hole=0.45
                )

                fig.update_layout(
                    template="plotly_dark"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        if questions:

            st.subheader("Recent Questions")

            st.dataframe(
                pd.DataFrame(questions),
                use_container_width=True,
                hide_index=True
            )

    else:

        st.info(
            "Upload your syllabus PDF to activate the dashboard."
        )

        st.markdown("""
        ### Get started

        1. Upload your syllabus PDF.
        2. Analyze the complete syllabus.
        3. Identify important topics.
        4. Generate seven questions.
        5. Download your question paper.
        """)


# ==========================================
# SYLLABUS ANALYZER
# ==========================================

elif page == "Syllabus Analyzer":

    st.header("📄 Automatic Syllabus Analyzer")

    uploaded_file = st.file_uploader(
        "Upload your syllabus PDF",
        type=["pdf"]
    )

    if uploaded_file:

        st.success(
            f"Uploaded: {uploaded_file.name}"
        )

        if st.button(
            "🚀 Analyze Syllabus",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Reading and analyzing syllabus..."
                ):

                    text = read_pdf(uploaded_file)

                    if not text.strip():

                        st.error(
                            "No readable text found. "
                            "Please upload a text-based PDF."
                        )

                    else:

                        analysis = analyze_syllabus(text)

                        st.session_state.analysis = analysis

                        st.session_state.questions = []

                        st.session_state.syllabus_name = (
                            uploaded_file.name
                        )

                        st.success(
                            "Syllabus analysis completed!"
                        )

            except Exception as e:

                st.error(
                    f"Analysis error: {e}"
                )

    analysis = st.session_state.analysis

    if analysis:

        st.divider()

        st.subheader("📈 Analysis Results")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Units",
            analysis["total_units"]
        )

        c2.metric(
            "Topics",
            analysis["total_topics"]
        )

        c3.metric(
            "Total Words",
            analysis["total_words"]
        )

        st.subheader("Important Topics")

        if analysis["topics"]:

            df = pd.DataFrame(analysis["topics"])

            st.dataframe(
                df[
                    [
                        "unit",
                        "topic",
                        "frequency",
                        "importance"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No topics extracted. Try another PDF."
            )


# ==========================================
# QUESTION GENERATOR
# ==========================================

elif page == "Question Generator":

    st.header("🧠 AI Question Generator")

    analysis = st.session_state.analysis

    if not analysis:

        st.warning(
            "Please analyze a syllabus PDF first."
        )

    else:

        col1, col2 = st.columns(2)

        with col1:

            marks = st.selectbox(
                "Select Question Marks",
                [5, 10]
            )

            mode = st.selectbox(
                "Question Organization",
                ["Mixed", "Unit-wise"]
            )

        with col2:

            selected_unit = None

            if mode == "Unit-wise":

                selected_unit = st.selectbox(
                    "Select Unit",
                    list(analysis["units"].keys())
                )

            st.info(
                f"{total_questions} questions will be generated. Review and edit them before exporting."
            )

        if st.button(
            "✨ Generate Question Paper",
            use_container_width=True
        ):

            questions = generate_questions(
                analysis=analysis,
                marks=marks,
                mode=mode,
                selected_unit=selected_unit,
                total_questions=7
            )

            st.session_state.questions = questions

            st.success(
                f"{len(questions)} questions generated!"
            )

        questions = st.session_state.questions

        if questions:

            st.divider()

            st.subheader("📝 Generated Question Paper")

            df = pd.DataFrame(questions)

            edited_df = st.data_editor(
                df,
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                disabled=[
                    "Rank",
                    "Unit",
                    "Marks",
                    "Importance Score",
                    "Topic"
                ]
            )

            updated_questions = edited_df.to_dict(
                orient="records"
            )

            st.session_state.questions = updated_questions

            stats = calculate_question_weightage(
                updated_questions
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Questions",
                len(updated_questions)
            )

            c2.metric(
                "Total Marks",
                stats["total_marks"]
            )

            c3.metric(
                "Average Importance",
                f'{stats["average_importance"]}%'
            )

            st.subheader("📊 Importance Ranking")

            chart_df = pd.DataFrame(
                updated_questions
            )

            fig = px.bar(
                chart_df,
                x="Rank",
                y="Importance Score",
                color="Importance Score",
                color_continuous_scale="Viridis"
            )

            fig.update_layout(
                template="plotly_dark"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            pdf_data = create_question_pdf(
                updated_questions,
                title="ExamForge AI Question Paper"
            )

            st.download_button(
                "📥 Download Question Paper PDF",
                data=pdf_data,
                file_name="ExamForge_Question_Paper.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            if st.button("💾 Save Question Paper"):

                save_paper(
                    st.session_state.syllabus_name,
                    updated_questions
                )

                st.success(
                    "Question paper saved!"
                )


# ==========================================
# QUESTION HISTORY
# ==========================================

elif page == "Question History":

    st.header("📚 Question Paper History")

    history = get_paper_history()

    if history:

        for paper in history:

            with st.expander(
                f"{paper['title']} | {paper['created_at']}"
            ):

                st.dataframe(
                    pd.DataFrame(paper["questions"]),
                    use_container_width=True,
                    hide_index=True
                )

                pdf_data = create_question_pdf(
                    paper["questions"]
                )

                st.download_button(
                    "Download Paper",
                    data=pdf_data,
                    file_name=(
                        f"ExamForge_{paper['id']}.pdf"
                    ),
                    mime="application/pdf",
                    key=f"download_{paper['id']}"
                )

    else:

        st.info(
            "No question papers saved yet."
        )


# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "About Project":

    st.header("🎓 About ExamForge AI")

    st.markdown("""
    ### ExamForge AI

    An intelligent syllabus-analysis and
    examination-question-generation platform.

    **Technology Stack**

    - Python
    - Streamlit
    - Natural Language Processing
    - Scikit-learn
    - Pandas
    - NumPy
    - Plotly
    - ReportLab
    - SQLite

    **Project Objective**

    Automatically analyze academic syllabus documents
    and generate ranked, expected examination questions.

    **Developer Project: ExamForge AI**
    """)
