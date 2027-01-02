import streamlit as st
import pandas as pd
import plotly.express as px


def load_dashboard_css():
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

    .glass-card {
        background: rgba(255,255,255,0.075);
        border: 1px solid rgba(255,255,255,0.15);
        border-radius: 18px;
        padding: 22px;
        backdrop-filter: blur(16px);
        box-shadow: 0 10px 30px rgba(0,0,0,0.25);
        margin-bottom: 15px;
        transition: 0.3s ease;
    }

    .glass-card:hover {
        transform: translateY(-4px);
        border-color: #8b5cf6;
        box-shadow: 0 15px 35px rgba(139,92,246,0.2);
    }

    .hero-title {
        font-size: 35px;
        font-weight: 850;
        background: linear-gradient(90deg,#a78bfa,#38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .metric-label {
        color: #a5b4fc;
        font-size: 13px;
    }

    .metric-value {
        color: #ffffff;
        font-size: 30px;
        font-weight: 800;
    }

    .section-title {
        color: #c4b5fd;
        font-size: 21px;
        font-weight: 750;
        margin-top: 20px;
    }

    </style>
    """, unsafe_allow_html=True)


def metric_card(label, value, description=""):
    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div style="color:#94a3b8;font-size:12px;">
            {description}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_dashboard(analysis=None, stats=None, history=None):

    load_dashboard_css()

    stats = stats or {}
    history = history or []

    st.markdown(
        '<div class="hero-title">EXAMFORGE AI</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Smart Question Paper Generator | Admin Analytics"
    )

    st.markdown(
        '<div class="section-title">Overview Analytics</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card(
            "TOTAL PAPERS",
            stats.get("total_papers", 0),
            "Papers generated"
        )

    with col2:
        metric_card(
            "TOTAL QUESTIONS",
            stats.get("total_questions", 0),
            "Questions generated"
        )

    with col3:
        metric_card(
            "TOTAL SUBJECTS",
            stats.get("total_subjects", 0),
            "Subjects analysed"
        )

    with col4:
        metric_card(
            "SYLLABUS UNITS",
            analysis.get("total_units", 0) if analysis else 0,
            "Currently uploaded syllabus"
        )

    st.markdown(
        '<div class="section-title">Generation Analytics</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    daily = stats.get("daily_activity", [])

    with left:
        st.markdown(
            '<div class="glass-card">Daily Paper Generation</div>',
            unsafe_allow_html=True
        )

        if daily:
            df = pd.DataFrame(daily)

            fig = px.bar(
                df,
                x="date",
                y="paper_count",
                title="Papers generated per day",
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=50, b=10)
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No generation activity available yet.")

    with right:
        st.markdown(
            '<div class="glass-card">Subject Analytics</div>',
            unsafe_allow_html=True
        )

        subjects = stats.get("subject_stats", [])

        if subjects:
            df = pd.DataFrame(subjects)

            fig = px.pie(
                df,
                names="subject",
                values="paper_count",
                hole=0.55,
                title="Subject-wise paper generation",
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=50, b=10)
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("Subject statistics will appear here.")

    st.markdown(
        '<div class="section-title">Syllabus Intelligence</div>',
        unsafe_allow_html=True
    )

    if analysis and analysis.get("topics"):

        topic_df = pd.DataFrame(analysis["topics"])

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Detected Topics",
                analysis.get("total_topics", 0)
            )

            st.metric(
                "Total Words",
                analysis.get("word_count", 0)
            )

        with col2:
            st.metric(
                "Average Importance Score",
                f"{analysis.get('average_importance', 0)}%"
            )

        fig = px.bar(
            topic_df.head(12),
            x="importance",
            y="topic",
            color="unit",
            orientation="h",
            title="Top 12 topic importance scores",
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            topic_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Upload a syllabus PDF to view topic intelligence."
        )

    st.markdown(
        '<div class="section-title">Recent Question Papers</div>',
        unsafe_allow_html=True
    )

    if history:
        history_df = pd.DataFrame(history)
        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No previous question papers found.")
