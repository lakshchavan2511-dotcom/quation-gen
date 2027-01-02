import streamlit as st
import pandas as pd
import plotly.express as px


# ==========================================
# EXAMFORGE AI - PREMIUM GLASS UI
# ==========================================

def load_dashboard_css():

    st.markdown("""
    <style>

    /* Main background */
    .stApp {
        background:
            radial-gradient(circle at 10% 10%,
            rgba(91, 33, 182, 0.28), transparent 35%),
            radial-gradient(circle at 90% 85%,
            rgba(6, 182, 212, 0.20), transparent 35%),
            linear-gradient(135deg,
            #070B1B 0%, #10152D 50%, #090D20 100%);
        color: #F8FAFC;
    }

    /* Animated background glow */
    @keyframes glow {
        0% { opacity: 0.45; }
        50% { opacity: 0.85; }
        100% { opacity: 0.45; }
    }

    /* Main content */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    /* Glass card */
    .glass-card {
        background: rgba(255, 255, 255, 0.055);
        border: 1px solid rgba(255, 255, 255, 0.13);
        border-radius: 20px;
        padding: 22px;
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        box-shadow: 0 10px 35px rgba(0, 0, 0, 0.22);
        transition: all 0.3s ease;
        margin-bottom: 15px;
    }

    .glass-card:hover {
        transform: translateY(-5px);
        border-color: rgba(34, 211, 238, 0.55);
        box-shadow: 0 15px 40px rgba(34, 211, 238, 0.12);
    }

    /* Hero heading */
    .hero-title {
        font-size: 38px;
        font-weight: 850;
        letter-spacing: -1.5px;
        background: linear-gradient(
            90deg,
            #FFFFFF,
            #A78BFA,
            #22D3EE
        );
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 5px;
    }

    .hero-subtitle {
        color: #A5B4D4;
        font-size: 15px;
        margin-bottom: 25px;
    }

    /* Metric cards */
    .metric-label {
        color: #A5B4D4;
        font-size: 13px;
        font-weight: 600;
    }

    .metric-value {
        color: #FFFFFF;
        font-size: 31px;
        font-weight: 800;
        margin-top: 8px;
    }

    .metric-icon {
        font-size: 27px;
        margin-bottom: 12px;
    }

    /* Section title */
    .section-title {
        color: #F8FAFC;
        font-size: 21px;
        font-weight: 750;
        margin-top: 24px;
        margin-bottom: 14px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            rgba(15, 23, 42, 0.98),
            rgba(30, 27, 75, 0.96)
        );
        border-right: 1px solid rgba(255,255,255,0.10);
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button {
        border: 1px solid rgba(255,255,255,0.22);
        border-radius: 12px;
        color: white;
        background: linear-gradient(
            135deg,
            #7C3AED,
            #2563EB,
            #0891B2
        );
        font-weight: 700;
        padding: 10px 20px;
        box-shadow: 0 5px 18px rgba(79,70,229,0.30);
        transition: all 0.25s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 9px 25px rgba(34,211,238,0.30);
        border-color: #67E8F9;
        color: white;
    }

    /* Input fields */
    .stTextInput input,
    .stNumberInput input,
    .stSelectbox div[data-baseweb="select"] {
        background: rgba(255,255,255,0.06);
        border-radius: 10px;
        color: white;
        border-color: rgba(255,255,255,0.15);
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(255,255,255,0.045);
        border: 1px dashed rgba(103,232,249,0.45);
        border-radius: 15px;
        padding: 12px;
    }

    /* Dataframe */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 14px;
        overflow: hidden;
    }

    /* Hide default decoration */
    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """, unsafe_allow_html=True)


# ==========================================
# METRIC CARD
# ==========================================

def metric_card(label, value, icon="📊"):

    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# DASHBOARD
# ==========================================

def render_dashboard(
    analysis=None,
    stats=None,
    history=None
):

    load_dashboard_css()

    stats = stats or {}
    history = history or []

    st.markdown("""
    <div class="hero-title">
        EXAMFORGE AI
    </div>
    <div class="hero-subtitle">
        Intelligent Question Paper Generation Platform
        | Analytics Command Center
    </div>
    """, unsafe_allow_html=True)

    # Main statistics
    total_papers = stats.get("total_papers", 0)
    total_questions = stats.get("total_questions", 0)

    total_units = 0
    total_topics = 0

    if analysis:
        total_units = analysis.get("total_units", 0)
        total_topics = analysis.get("total_topics", 0)

    st.markdown(
        '<div class="section-title">Platform Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Total Papers", total_papers, "📄")

    with col2:
        metric_card("Questions Created", total_questions, "🧠")

    with col3:
        metric_card("Syllabus Units", total_units, "📚")

    with col4:
        metric_card("Syllabus Topics", total_topics, "🎯")

    # Analysis information
    if analysis:

        st.markdown(
            '<div class="section-title">Syllabus Intelligence</div>',
            unsafe_allow_html=True
        )

        a, b = st.columns(2)

        with a:
            st.markdown("""
            <div class="glass-card">
                <div class="metric-label">Average Topic Importance</div>
                <div class="metric-value">
                    """ + str(analysis.get("average_importance", 0))
                    + """%
                </div>
            </div>
            """, unsafe_allow_html=True)

        with b:
            st.markdown("""
            <div class="glass-card">
                <div class="metric-label">Total Syllabus Words</div>
                <div class="metric-value">
                    """ + str(analysis.get("word_count", 0))
                    + """
                </div>
            </div>
            """, unsafe_allow_html=True)

        topics = analysis.get("topics", [])

        if topics:
            topic_df = pd.DataFrame(topics)

            if "importance" in topic_df.columns:
                topic_df = topic_df.sort_values(
                    "importance",
                    ascending=True
                ).tail(10)

                fig = px.bar(
                    topic_df,
                    x="importance",
                    y="topic",
                    orientation="h",
                    title="Top Topic Importance Scores",
                    color="importance",
                    color_continuous_scale=[
                        "#312E81",
                        "#7C3AED",
                        "#22D3EE"
                    ]
                )

                fig.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#E2E8F0",
                    height=420,
                    margin=dict(l=10, r=10, t=50, b=10)
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    # Subject analytics
    subject_stats = stats.get("subject_stats", [])

    if subject_stats:

        st.markdown(
            '<div class="section-title">Subject Analytics</div>',
            unsafe_allow_html=True
        )

        subject_df = pd.DataFrame(subject_stats)

        if "subject" in subject_df.columns:
            fig = px.pie(
                subject_df,
                names="subject",
                values="paper_count",
                hole=0.55,
                title="Papers by Subject",
                color_discrete_sequence=[
                    "#8B5CF6",
                    "#06B6D4",
                    "#3B82F6",
                    "#EC4899",
                    "#10B981"
                ]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                height=390
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # Daily activity
    daily_activity = stats.get("daily_activity", [])

    if daily_activity:

        st.markdown(
            '<div class="section-title">Daily Activity</div>',
            unsafe_allow_html=True
        )

        daily_df = pd.DataFrame(daily_activity)

        if "day" in daily_df.columns:
            fig = px.bar(
                daily_df,
                x="day",
                y="paper_count",
                title="Question Papers Generated",
                color="paper_count",
                color_continuous_scale=[
                    "#4C1D95",
                    "#7C3AED",
                    "#22D3EE"
                ]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                height=350
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # Recent history
    st.markdown(
        '<div class="section-title">Recent Question Papers</div>',
        unsafe_allow_html=True
    )

    if history:

        history_df = pd.DataFrame(history)

        preferred_columns = [
            "id",
            "title",
            "subject",
            "total_questions",
            "total_marks",
            "created_at"
        ]

        available_columns = [
            col for col in preferred_columns
            if col in history_df.columns
        ]

        st.dataframe(
            history_df[available_columns],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No question papers generated yet. "
            "Generate your first paper to see it here."
        )

    st.markdown("""
    <div style="
        text-align:center;
        color:#94A3B8;
        padding:25px 0;
        font-size:12px;">
        EXAMFORGE AI • Smart Question Paper Generator
    </div>
    """, unsafe_allow_html=True)
