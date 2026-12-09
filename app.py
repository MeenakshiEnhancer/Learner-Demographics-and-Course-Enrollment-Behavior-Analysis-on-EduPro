
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Page settings
st.set_page_config(
    page_title="EduPro Analytics",
    page_icon="📊",
    layout="wide"
)

# Dashboard styling
st.markdown("""
<style>
.stApp {
    background-color: #FAF8FF;
}
[data-testid="stSidebar"] {
    background-color: #F0EBFA;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
}
h1, h2, h3 {
    color: #514568;
}
[data-testid="stMetric"] {
    border-radius: 12px;
    padding: 13px;
    border: 1px solid #E5D9F2;
    background-color: #F3ECFA;
}
[data-testid="stMetricLabel"] {
    color: #766B8A;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #514568;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# Chart colours
colors = [
    "#CDBDEB", "#F4C6D7", "#BFE3D0", "#BFDDF2",
    "#F7E2AD", "#E8C9B5", "#D9D0EC", "#F5D6C6",
    "#C5E1DC", "#D6E5FA", "#F3D9E5", "#E5D7B8"
]

sns.set_style("whitegrid")

# Load data
df = pd.read_csv("merged_learner_data.csv")

# Dashboard heading
st.title("EduPro | Learner Analytics Dashboard")
st.write("Understanding learner demographics, course preferences and enrollment behavior.")
st.divider()

# Sidebar filters
st.sidebar.title("Dashboard Filters")
st.sidebar.write("Select filters to explore the data.")

age = st.sidebar.selectbox(
    "Age Group",
    ["All"] + sorted(df["AgeGroup"].dropna().unique().tolist())
)

gender = st.sidebar.selectbox(
    "Gender",
    ["All"] + sorted(df["Gender"].dropna().unique().tolist())
)

category = st.sidebar.selectbox(
    "Course Category",
    ["All"] + sorted(df["CourseCategory"].dropna().unique().tolist())
)

level = st.sidebar.selectbox(
    "Course Level",
    ["All"] + sorted(df["CourseLevel"].dropna().unique().tolist())
)

# Apply filters
data = df.copy()

if age != "All":
    data = data[data["AgeGroup"] == age]

if gender != "All":
    data = data[data["Gender"] == gender]

if category != "All":
    data = data[data["CourseCategory"] == category]

if level != "All":
    data = data[data["CourseLevel"] == level]

if data.empty:
    st.warning("No records found. Please change the filters.")
    st.stop()

# Calculate KPI values
total_enrollments = data["TransactionID"].nunique()
total_learners = data["UserID"].nunique()

female = data[data["Gender"] == "Female"]["UserID"].nunique()
male = data[data["Gender"] == "Male"]["UserID"].nunique()

female_percentage = female / total_learners * 100
male_percentage = male / total_learners * 100

courses = data.groupby("UserID")["CourseID"].nunique()
average_courses = courses.mean()

user_counts = data["UserID"].value_counts()
top_learners = max(1, int(len(user_counts) * 0.10))
top_share = user_counts.head(top_learners).sum() / total_enrollments * 100

# All KPI cards at the top
st.subheader("Learner Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Enrollments", f"{total_enrollments:,}")
c2.metric("Unique Learners", f"{total_learners:,}")
c3.metric("Female Participation", f"{female_percentage:.2f}%")
c4.metric("Male Participation", f"{male_percentage:.2f}%")

c5, c6 = st.columns(2)

c5.metric("Average Courses per Learner", f"{average_courses:.2f}")
c6.metric("Top 10% Learner Enrollment Share", f"{top_share:.2f}%")

st.divider()

# Age-wise enrollment
st.subheader("Enrollment Analysis")

left, right = st.columns(2)

with left:
    st.markdown("**Age-wise Enrollment**")

    age_data = data["AgeGroup"].value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    sns.barplot(
        x=age_data.index,
        y=age_data.values,
        color=colors[0],
        ax=ax
    )
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Enrollments")
    ax.tick_params(axis="x", labelrotation=15, labelsize=8)
    ax.set_title("Enrollments by Age Group", fontsize=10)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Gender-based course preferences
with right:
    st.markdown("**Gender-based Course Preferences**")

    gender_data = pd.crosstab(data["CourseCategory"], data["Gender"])

    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    gender_data.plot(
        kind="bar",
        color=colors[:len(gender_data.columns)],
        ax=ax
    )
    ax.set_xlabel("Course Category")
    ax.set_ylabel("Enrollments")
    ax.tick_params(axis="x", labelrotation=25, labelsize=8)
    ax.set_title("Course Preferences by Gender", fontsize=10)
    ax.legend(title="Gender", fontsize=8)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Course category popularity
st.subheader("Course Preferences")

left, right = st.columns(2)

with left:
    st.markdown("**Course Category Popularity**")

    category_data = data["CourseCategory"].value_counts()

    fig, ax = plt.subplots(figsize=(4, 3))
    ax.pie(
        category_data.values,
        labels=category_data.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=colors[:len(category_data)],
        textprops={"fontsize": 7},
        wedgeprops={"width": 0.45, "edgecolor": "white"}
    )
    ax.set_title("Enrollment by Category", fontsize=10)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Course level preferences
with right:
    st.markdown("**Course Level Preferences**")

    level_data = data["CourseLevel"].value_counts()

    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    sns.barplot(
        x=level_data.index,
        y=level_data.values,
        color=colors[2],
        ax=ax
    )
    ax.set_xlabel("Course Level")
    ax.set_ylabel("Enrollments")
    ax.set_title("Enrollments by Course Level", fontsize=10)
    ax.tick_params(axis="x", labelsize=8)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Age group and course level comparison
st.subheader("Learner Demographic Comparison")

left, right = st.columns(2)

with left:
    st.markdown("**Age Group vs Course Level**")

    age_level = pd.crosstab(data["AgeGroup"], data["CourseLevel"])

    fig, ax = plt.subplots(figsize=(4.5, 2.8))
    sns.heatmap(
        age_level,
        annot=True,
        fmt="d",
        cmap="Pastel1",
        linewidths=1,
        annot_kws={"size": 8},
        ax=ax
    )
    ax.set_title("Course Level Across Age Groups", fontsize=10)
    ax.set_xlabel("Course Level")
    ax.set_ylabel("Age Group")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# Course type distribution
with right:
    if "CourseType" in data.columns:
        st.markdown("**Course Type Distribution**")

        type_data = data["CourseType"].value_counts()

        fig, ax = plt.subplots(figsize=(4, 3))
        ax.pie(
            type_data.values,
            labels=type_data.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=colors[:len(type_data)],
            textprops={"fontsize": 8},
            wedgeprops={"width": 0.45, "edgecolor": "white"}
        )
        ax.set_title("Enrollment by Course Type", fontsize=10)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


