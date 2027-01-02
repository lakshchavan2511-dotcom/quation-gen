import streamlit as st
import pandas as pd
import plotly.express as px


def load_dashboard_css():
    """Load modern glassmorphism dashboard styling."""

    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(
                    circle at top left,
                    #202b55 0%,
                    #0b1020 45%,
                    #080b16 100%
                );
        }

        .glass-card {
            background: rgba(255,255,255,0.07);
            border: 1px solid rgba(255,255,255,0.13);
            border-radius: 18px;
            padding: 22px;
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 30px rgba(0,0,0,0.20);
            transition: all 0.3s ease;
        }

        .glass-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 14px 35px rgba(80,100,200,0.20);
        }

        .hero-title {
            font-size: 34px;
            font-weight: 800;
            color: #ffffff;
            margin-bottom: 5px;
        }

        .hero-subtitle {
            color: #aebbd8;
            font-size: 15px;
        }

        .metric-label {
            color: #b9c4df;
            font-size: 13px;
        }

        .metric-value {
            font-size: 30px;
            font-weight: 800;
            color: #ffffff;
        }

        .section-title {
            font-size: 21px;
            font-weight: 700;
            color: #ffffff;
            margin-top: 22px;
        }

        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.10);
            padding: 15px;
            border-radius: 15px;
        }

        div[data-testid="stPlotlyChart"] {
            background: rgba(255,255,255,0.04);
            border-radius: 15px;
            padding: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def metric_card(label, value, icon):
    """Display an attractive dashboard metric."""

    st.markdown(
        f"""
        <div class="glass-card">
            <div style="font-size:25px">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_dashboard(analysis=None, stats=None, history=None):
    """Render complete ExamForge AI dashboard."""

    stats = stats or {}
    history = history or []

    st.markdown(
        """
        <div class="hero-title">
            🎓 ExamForge AI
        </div>
        <div class="hero-subtitle">
            Smart Question Paper Generator
            | College Examination Pattern
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(" ")

    total_papers = stats.get("total_papers", 0)
    total_questions = stats.get("total_questions", 0)

    total_units = (
        analysis.get("total_units", 0)
        if analysis else 0
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "Papers Generated",
            total_papers,
            "📄"
        )

    with col2:
        metric_card(
            "Questions Generated",
            total_questions,
            "📝"
        )

    with col3:
        metric_card(
            "Syllabus Units",
            total_units,
            "📚"
        )

    st.markdown(
        '<div class="section-title">📊 Analytics Overview</div>',
        unsafe_allow_html=True
    )

    daily_activity = stats.get("daily_activity", [])

    if daily_activity:

        daily_df = pd.DataFrame(daily_activity)

        daily_df["day"] = pd.to_datetime(
            daily_df["day"]
        )

        figure = px.bar(
            daily_df,
            x="day",
            y="paper_count",
            title="Daily Paper Generation",
            labels={
                "day": "Date",
                "paper_count": "Papers"
            }
        )

        figure.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=50, b=20)
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    else:

        st.info(
            "Generate your first question paper "
            "to see daily analytics."
        )

    subject_stats = stats.get("subject_stats", [])

    if subject_stats:

        subject_df = pd.DataFrame(subject_stats)

        figure = px.pie(
            subject_df,
            names="subject",
            values="paper_count",
            title="Subject-wise Paper Generation",
            hole=0.45
        )

        figure.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=50, b=20)
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    st.markdown(
        '<div class="section-title">⭐ Syllabus Topic Analysis</div>',
        unsafe_allow_html=True
    )

    if analysis and analysis.get("topics"):

        topic_df = pd.DataFrame(
            analysis["topics"]
        )

        topic_df = topic_df.sort_values(
            "importance",
            ascending=False
        ).head(10)

        figure = px.bar(
            topic_df,
            x="importance",
            y="topic",
            color="unit",
            orientation="h",
            title="Top 10 Topic Importance Scores",
            labels={
                "importance": "Relative Score",
                "topic": "Topic"
            }
        )

        figure.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis={"categoryorder": "total ascending"},
            margin=dict(l=20, r=20, t=50, b=20)
        )

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    else:

        st.info(
            "Upload and analyse a syllabus to view "
            "topic importance analytics."
        )

    st.markdown(
        '<div class="section-title">📂 Recent Papers</div>',
        unsafe_allow_html=True
    )

    if history:

        history_df = pd.DataFrame(history)

        visible_columns = [
            column
            for column in [
                "id",
                "subject",
                "total_questions",
                "total_marks",
                "created_at"
            ]
            if column in history_df.columns
        ]

        st.dataframe(
            history_df[visible_columns],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No previous question papers available."
        )

    st.markdown("---")

    st.caption(
        "ExamForge AI | Syllabus-based practice "
        "question paper generation | 30-mark pattern"
    )
