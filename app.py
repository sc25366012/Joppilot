import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(
    page_title="JobPilot",
    page_icon="🎯",
    layout="wide"
)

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

    st.title("🎯 JobPilot")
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

    if st.button("🔍 Analyze Jobs"):

        temp_df = df.copy()

        if selected_category != "All":
            temp_df = temp_df[
                temp_df["Job Category"] == selected_category
            ]
        if selected_experience != "All":
            temp_df = temp_df[
                temp_df["Experience"] == selected_experience
            ]

        # FIX: results list must be created regardless of the experience
        # filter branch above (previously it was nested inside the "if
        # selected_experience != 'All'" block, causing a NameError whenever
        # the user left Experience set to "All").
        results = []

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

            matched_skills_row = sorted(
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
                    ", ".join(matched_skills_row),

                "Missing Skills":
                    ", ".join(missing),

                "Required Skills":
                    row["Required Skills"],

                # FIX: keep the full required-skill list on the row itself
                # so we can rebuild the radar chart / skill-gap section
                # from `top_job` later, instead of relying on leftover
                # loop variables from the *last* row iterated (which was
                # the original bug: it showed stats for a random job, not
                # for the actual best match).
                "_required_skills_list": required_skills,
                "_matched_skills_list": matched_skills_row,
                "_missing_skills_list": missing

            })

        result_df = pd.DataFrame(results)

        result_df = result_df.sort_values(
            by="Match Score",
            ascending=False
        )
        top10 = result_df.head(10)

        display_cols = [
            "Job Title", "Category", "JLPT", "Match Score",
            "Matched Skills", "Missing Skills", "Required Skills"
        ]

        st.dataframe(
            top10[display_cols],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("🏆 Top Recommended Jobs")

        st.dataframe(
            result_df[display_cols],
            use_container_width=True
        )

        if len(result_df):

            top_job = result_df.iloc[0]

            # FIX: everything below now reads from top_job's own stored
            # lists, instead of stray "required_skills" / "matched_skills"
            # / "missing_skills" variables left over from the for-loop.
            required_skills = top_job["_required_skills_list"]
            matched_skills = top_job["_matched_skills_list"]
            missing_skills = top_job["_missing_skills_list"]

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

            if matched_skills:

                for skill in matched_skills:

                    st.markdown(
                        f"""
                        <span style="
                            background:#4CAF50;
                            color:white;
                            padding:6px 12px;
                            border-radius:15px;
                            margin-right:8px;">
                        {skill.strip()}
                        </span>
                        """,
                        unsafe_allow_html=True
                    )
            else:
                st.info("No matched skills")

            st.write("### 📚 Skills to Learn")

            if missing_skills:

                for skill in missing_skills:

                    st.markdown(
                        f"""
                        <span style="
                            background:#f44336;
                            color:white;
                            padding:6px 12px;
                            border-radius:15px;
                            margin-right:8px;">
                        {skill}
                        </span>
                        """,
                        unsafe_allow_html=True
                    )
                st.success(
                    "Final Step: Build Portfolio Project"
                )
            else:
                st.info("No missing skills — you're fully qualified for this role! 🎉")

            st.divider()

            st.subheader("📊 Skill Gap Analysis")

            total_required = len(required_skills)
            total_have = len(matched_skills)
            total_missing = len(missing_skills)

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
            else:
                percent = 0

            st.write("### Skills You Already Have")

            if matched_skills:

                cols = st.columns(4)

                for i, skill in enumerate(matched_skills):
                    cols[i % 4].success(skill)
            else:
                st.info("None yet")

            st.write("### Skills You Need")

            if missing_skills:

                cols = st.columns(4)

                for i, skill in enumerate(missing_skills):
                    cols[i % 4].error(skill)
            else:
                st.info("None — great job!")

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
            radar_skills = required_skills[:6]

            if len(radar_skills) >= 3:

                user_values = []
                market_values = []

                for skill in radar_skills:

                    market_values.append(1)

                    if skill in matched_skills:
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

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.write("### 📄 Job Description")

                st.write(
                    top_job["Required Skills"]
                )
            else:
                st.info("Not enough required skills to draw a radar chart for this job.")

        else:
            st.warning("No jobs matched your filters. Try adjusting Category or Experience.")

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
            <h2>{total_jobs:,}</h2>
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
            <h2>{total_categories}</h2>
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
            <h2>{total_skills}</h2>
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

    st.divider()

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

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()
