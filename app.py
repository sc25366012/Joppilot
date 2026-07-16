import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# =========================
# Page Config
# =========================

st.set_page_config(
    page_title="JobPilot",
    page_icon="🌸",
    layout="wide"
)

# =========================
# Load CSS
# =========================

def load_css():
    with open("css/style.css", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

# Falling sakura petals overlay (matches .sakura-petals rules in style.css)
st.markdown(
    '<div class="sakura-petals">' + ("<span>🌸</span>" * 30) + '</div>',
    unsafe_allow_html=True
)

SAKURA_COLORWAY = [
    "#F2A4B8", "#D6486E", "#FFD3E0", "#9BCBA4",
    "#F3C6D9", "#C9A3E0", "#FFE1A3", "#9FC3E0",
    "#F5B98A", "#E89A8A"
]

def style_fig(fig):
    """Apply the sakura theme to a Plotly figure (light bg, pink palette)."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#5B3A44", family="Sarabun, sans-serif"),
        colorway=SAKURA_COLORWAY,
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )
    fig.update_xaxes(gridcolor="#FADCE4", zerolinecolor="#FADCE4")
    fig.update_yaxes(gridcolor="#FADCE4", zerolinecolor="#FADCE4")
    return fig

st.title("🎯 JobPilot")
st.caption("IT Career Support Dashboard for Foreign Students")

# =========================
# Load Data
# =========================

@st.cache_data
def load_data():
    return pd.read_excel("data/jobs6.xlsx")

df = load_data()

SKILL_COLUMNS = [
    c for c in df.columns
    if c not in [
        "Job Title",
        "Job Category",
        "JLPT",
        "Experience",
        "Required Skills"
    ]
]

JLPT_RANK = {
    "Not Specified": 1,
    "N5": 1,
    "N4": 2,
    "N3": 3,
    "N2": 4,
    "N1": 5
}

# =========================
# Sidebar
# =========================

st.sidebar.title("🎯 JobPilot")

page = st.sidebar.radio(
    "Menu",
    [
        "Career Match",
        "Market Dashboard"
    ]
)

# =========================
# Career Match
# =========================

if page == "Career Match":

    st.subheader("Career Match")
    st.subheader("IT Career Match Dashboard")

    col1, col2 = st.columns(2)

    with col1:
        jlpt = st.selectbox(
            "JLPT Level",
            ["N5", "N4", "N3", "N2", "N1"]
        )

    with col2:

        category_list = ["All"] + sorted(df["Job Category"].dropna().unique())

        selected_category = st.selectbox(
            "Job Category",
            category_list
        )

        experience_list = ["All"] + sorted(df["Experience"].dropna().unique())

        selected_experience = st.selectbox(
            "Experience",
            experience_list
        )

    selected_skills = st.multiselect(
        "Select Your Skills",
        sorted(SKILL_COLUMNS)
    )

    results = []

    # Fix #2: create temp_df before filtering
    temp_df = df.copy()

    if selected_category != "All":
        temp_df = temp_df[
            temp_df["Job Category"] == selected_category
        ]

    if selected_experience != "All":
        temp_df = temp_df[
            temp_df["Experience"] == selected_experience
        ]

    # Fix #3: loop must run regardless of experience filter, so it's
    # outside the "if selected_experience != 'All'" block
    for _, row in temp_df.iterrows():

        required_skills = []

        for skill in SKILL_COLUMNS:
            if row[skill] == 1:
                required_skills.append(skill)

        matched = len(
            set(required_skills)
            & set(selected_skills)
        )

        if len(required_skills) == 0:
            skill_score = 0
        else:
            skill_score = (
                matched / len(required_skills)
            ) * 80

        user_jlpt = JLPT_RANK[jlpt]

        job_jlpt = JLPT_RANK.get(
            row["JLPT"],
            1
        )

        if user_jlpt >= job_jlpt:
            jlpt_score = 20
        else:
            jlpt_score = (
                user_jlpt / job_jlpt
            ) * 20

        score = round(
            skill_score + jlpt_score,
            1
        )

        missing = sorted(
            list(
                set(required_skills)
                - set(selected_skills)
            )
        )

        matched_skills = sorted(
            list(
                set(required_skills)
                & set(selected_skills)
            )
        )

        results.append({

            "Job Title": row["Job Title"],

            "Category": row["Job Category"],

            "JLPT": row["JLPT"],

            "Match Score": score,

            "Matched Skills":
                ", ".join(matched_skills),

            "Missing Skills":
                ", ".join(missing),

            "Required Skills":
                row["Required Skills"]

        })

    result_df = pd.DataFrame(results)

    if len(result_df):

        result_df = result_df.sort_values(
            by="Match Score",
            ascending=False
        )

        st.subheader("🏆 Best Matching Categories")
        st.caption("Based on your selected skills, these career paths have the strongest fit")

        category_stats = (
            result_df.groupby("Category")
            .agg(
                avg_score=("Match Score", "mean"),
                job_count=("Match Score", "count")
            )
            .reset_index()
        )

        category_stats["avg_score"] = category_stats["avg_score"].round(1)

        category_stats = category_stats.sort_values(
            by="avg_score",
            ascending=False
        )

        top_categories = category_stats.head(3)

        MEDALS = ["🥇", "🥈", "🥉"]

        cards_html = '<div class="rank-cards">'

        for i, (_, row) in enumerate(top_categories.iterrows(), start=1):

            badge = MEDALS[i - 1]
            score = row["avg_score"]
            job_count = int(row["job_count"])

            cards_html += (
                f'<div class="rank-card top3">'
                f'<div class="rank-badge">{badge}</div>'
                f'<div class="rank-info">'
                f'<div class="rank-title">{row["Category"]}</div>'
                f'<div class="rank-meta">Based on {job_count} job posting{"s" if job_count != 1 else ""}</div>'
                f'</div>'
                f'<div class="rank-score">'
                f'<div class="score-value">{score}%</div>'
                f'<div class="score-bar">'
                f'<div class="score-fill" style="width:{score}%;"></div>'
                f'</div></div></div>'
            )

        cards_html += "</div>"

        st.markdown(cards_html, unsafe_allow_html=True)

        # ---------------------------------------------------------
        # Skill gap for a specific chosen category (only when the
        # user has picked one instead of "All")
        # ---------------------------------------------------------

        if selected_category != "All":

            st.divider()

            st.subheader(f"🎯 Skill Gap for {selected_category}")
            st.caption("What the field actually demands vs. what you already have")

            total_category_jobs = len(temp_df)

            skill_demand = {}

            for skill in SKILL_COLUMNS:
                count = int(temp_df[skill].sum())
                if count > 0:
                    skill_demand[skill] = count

            required_in_category = sorted(
                skill_demand.keys(),
                key=lambda s: skill_demand[s],
                reverse=True
            )

            matched_in_category = [
                s for s in required_in_category if s in selected_skills
            ]

            missing_in_category = [
                s for s in required_in_category if s not in selected_skills
            ]

            if required_in_category:
                readiness = round(
                    len(matched_in_category) / len(required_in_category) * 100, 1
                )
            else:
                readiness = 0

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Skills Needed in Field", len(required_in_category))

            with col2:
                st.metric("You Already Have", len(matched_in_category))

            with col3:
                st.metric("Still Missing", len(missing_in_category))

            st.progress(readiness / 100)
            st.write(f"### Field Readiness: {readiness}%")

            st.write("### ✅ Skills You Have")

            if matched_in_category:

                items = "".join(f"<li>{s}</li>" for s in matched_in_category)

                st.markdown(
                    f'<ul class="skill-list matched">{items}</ul>',
                    unsafe_allow_html=True
                )
            else:
                st.info("None of your selected skills matched this field yet")

            st.write("### 📚 Skills to Learn (sorted by demand)")

            if missing_in_category:

                items = ""

                for s in missing_in_category:

                    demand_pct = round(
                        skill_demand[s] / total_category_jobs * 100
                    ) if total_category_jobs else 0

                    items += f"<li>{s} · {demand_pct}% of jobs</li>"

                st.markdown(
                    f'<ul class="skill-list missing">{items}</ul>',
                    unsafe_allow_html=True
                )
            else:
                st.success("You already cover every skill required in this field! 🎉")

        top_job = result_df.iloc[0]

        top_required_skills = [
            s.strip()
            for s in str(top_job["Required Skills"]).split(",")
            if s.strip()
        ]

        top_matched_skills = [
            s.strip()
            for s in str(top_job["Matched Skills"]).split(",")
            if s.strip()
        ]

        top_missing_skills = [
            s.strip()
            for s in str(top_job["Missing Skills"]).split(",")
            if s.strip()
        ]

        percent = 0

        st.success(
            f"🎉 Best Match : {top_job['Job Title']}"
        )

        score = top_job["Match Score"]

        st.metric(
            "Match Score",
            f"{score}%"
        )

        st.progress(score / 100)

        st.write("### ✅ Matched Skills")

        if top_matched_skills:

            items = "".join(f"<li>{s}</li>" for s in top_matched_skills)

            st.markdown(
                f'<ul class="skill-list matched">{items}</ul>',
                unsafe_allow_html=True
            )
        else:
            st.info("No matched skills")

        st.write("### 📚 Skills to Learn")

        if top_missing_skills:

            items = "".join(f"<li>{s}</li>" for s in top_missing_skills)

            st.markdown(
                f'<ul class="skill-list missing">{items}</ul>',
                unsafe_allow_html=True
            )
            st.success(
                "Final Step: Build Portfolio Project"
            )
        st.divider()

        st.subheader("📊 Skill Gap Analysis")

        total_required = len(top_required_skills)
        total_have = len(top_matched_skills)
        total_missing = len(top_missing_skills)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Required Skills", total_required)

        with col2:
            st.metric("Your Skills", total_have)

        with col3:
            st.metric("Missing Skills", total_missing)

        if total_required > 0:
            percent = round((total_have / total_required) * 100, 1)

            st.progress(percent / 100)

            st.write(f"### Skill Readiness : {percent}%")

        st.write("### Skills You Already Have")

        if top_matched_skills:

            cols = st.columns(4)

            for i, skill in enumerate(top_matched_skills):
                cols[i % 4].success(skill)

        st.write("### Skills You Need")

        if top_missing_skills:

            cols = st.columns(4)

            for i, skill in enumerate(top_missing_skills):
                cols[i % 4].error(skill)

        st.divider()

        st.subheader("🤖 AI Career Recommendation")

        if percent >= 80:

            st.success("""
            You already have most of the required skills.

            You are ready to apply for this position.

            Focus on building your portfolio and interview preparation.
            """)

        elif percent >= 50:

            st.warning("""
            You have a good foundation.

            Learning the missing skills will significantly improve your job opportunities.
            """)

        else:

            st.error("""
            You still have a considerable skill gap.

            It is recommended to study the missing skills before applying.
            """)

        st.divider()

        st.subheader("📈 Skill Radar Chart")

        # Top 6 skills of this job
        radar_skills = top_required_skills[:6]

        if len(radar_skills) >= 3:

            user_values = []
            market_values = []

            for skill in radar_skills:

                market_values.append(1)

                if skill in top_matched_skills:
                    user_values.append(1)
                else:
                    user_values.append(0)

            fig = go.Figure()

            fig.add_trace(go.Scatterpolar(
                r=user_values,
                theta=radar_skills,
                fill='toself',
                name='Your Skills'
            ))

            fig.add_trace(go.Scatterpolar(
                r=market_values,
                theta=radar_skills,
                fill='toself',
                name='Job Requirement'
            ))

            fig.update_layout(

                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )
                ),

                showlegend=True,
                height=500
            )

            fig = style_fig(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.write("### 📄 Job Description")

            st.write(
                top_job["Required Skills"]
            )
    else:
        st.info("No jobs match the current filters.")

# =========================
# Market Dashboard
# =========================

if page == "Market Dashboard":

    st.title("📊 IT Job Market Dashboard")

    # -------------------------
    # KPI
    # -------------------------

    total_jobs = len(df)

    total_categories = df["Job Category"].nunique()

    total_skills = len(SKILL_COLUMNS)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div style="
            background:#2563eb;
            padding:20px;
            border-radius:15px;
            text-align:center;
            color:white;
        ">
            <h4>💼 Total Jobs</h4>
            <h2>{len(df):,}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="
            background:#16a34a;
            padding:20px;
            border-radius:15px;
            text-align:center;
            color:white;
        ">
            <h4>📂 Categories</h4>
            <h2>{df['Job Category'].nunique()}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div style="
            background:#ea580c;
            padding:20px;
            border-radius:15px;
            text-align:center;
            color:white;
        ">
            <h4>🛠 Skills</h4>
            <h2>{len(SKILL_COLUMNS)}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        no_exp = (df["Experience"] == "No Experience").sum()

        st.markdown(f"""
        <div style="
            background:#7c3aed;
            padding:20px;
            border-radius:15px;
            text-align:center;
            color:white;
        ">
            <h4>🆕 No Experience</h4>
            <h2>{no_exp}</h2>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------
    # Skill Statistics
    # -------------------------

    skill_counter = {}

    for skill in SKILL_COLUMNS:
        skill_counter[skill] = int(df[skill].sum())

    skill_df = pd.DataFrame({
        "Skill": skill_counter.keys(),
        "Count": skill_counter.values()
    })

    skill_df = skill_df.sort_values(
        "Count",
        ascending=False
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            skill_df.head(20),
            x="Skill",
            y="Count",
            title="Top 20 Most Requested Skills"
        )

        fig = style_fig(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.pie(
            skill_df.head(10),
            names="Skill",
            values="Count",
            title="Top 10 Skill Distribution"
        )

        fig = style_fig(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # -------------------------
    # Job Category
    # -------------------------

    category_df = (
        df["Job Category"]
        .value_counts()
        .reset_index()
    )

    category_df.columns = [
        "Category",
        "Jobs"
    ]

    fig = px.bar(
        category_df,
        x="Category",
        y="Jobs",
        title="Job Categories"
    )

    fig = style_fig(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # -------------------------
    # JLPT
    # -------------------------

    jlpt_df = (
        df["JLPT"]
        .value_counts()
        .reset_index()
    )

    jlpt_df.columns = [
        "JLPT",
        "Jobs"
    ]

    fig = px.pie(
        jlpt_df,
        names="JLPT",
        values="Jobs",
        title="JLPT Requirement"
    )

    fig = style_fig(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # -------------------------
    # Search
    # -------------------------

    st.subheader("🔍 Search Jobs")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        keyword = st.text_input("Keyword")

    with col2:
        category = st.selectbox(
            "Job Category",
            ["All"] + sorted(df["Job Category"].dropna().unique())
        )

    with col3:
        jlpt = st.selectbox(
            "JLPT",
            ["All"] + sorted(df["JLPT"].dropna().unique())
        )

    with col4:
        experience = st.selectbox(
            "Experience",
            ["All"] + sorted(df["Experience"].dropna().unique())
        )

    search_df = df.copy()

    if keyword:
        search_df = search_df[
            search_df["Job Title"].str.contains(
                keyword,
                case=False,
                na=False
            )
        ]

    if category != "All":
        search_df = search_df[
            search_df["Job Category"] == category
        ]

    if jlpt != "All":
        search_df = search_df[
            search_df["JLPT"] == jlpt
        ]

    if experience != "All":
        search_df = search_df[
            search_df["Experience"] == experience
        ]

    st.write(f"### Found {len(search_df):,} jobs")
    st.dataframe(
        search_df,
        use_container_width=True,
        hide_index=True
    )
    # Fix #5: removed the duplicate/dead keyword-filter block that was
    # redundant with the filtering already done above.