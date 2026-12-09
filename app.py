import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EGSA2027 Plan vs Achievement",
    page_icon="📊",
    layout="wide"
)

st.title("EGSA2027 Half-Year Plan vs Achievement")
st.caption("Six-Month Plan vs Five-Month Achievement | 2026/27")

# ==========================================
# GITHUB DATA SOURCE
# ==========================================

GITHUB_URL = (
    "https://raw.githubusercontent.com/"
    "Walfaanaa/Six_month_plan_vs_achievement_26_27/"
    "main/Plan%20Vs%20achievement.xlsx"
)

ID = "id"
PLAN = "EGSA2027_Half_Year_plan"
ACHIEVEMENT = "EGSA2027_Half_Year_achievement"

# ==========================================
# REFRESH DATA
# ==========================================

if st.button("🔄 Refresh Latest GitHub Data"):
    st.cache_data.clear()
    st.rerun()

@st.cache_data(ttl=300)
def load_data():
    data = pd.read_excel(GITHUB_URL)

    data.columns = data.columns.astype(str).str.strip()

    required = [ID, PLAN, ACHIEVEMENT]

    missing = [c for c in required if c not in data.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return data[required].copy()

try:
    df = load_data()

    st.success("GitHub data loaded successfully.")

except Exception as e:
    st.error(f"GitHub data loading failed: {e}")
    st.stop()

# ==========================================
# DATA PREPARATION
# ==========================================

df[ID] = df[ID].astype("string").str.strip()

df[PLAN] = pd.to_numeric(df[PLAN], errors="coerce")
df[ACHIEVEMENT] = pd.to_numeric(
    df[ACHIEVEMENT], errors="coerce"
)

df = df.dropna(subset=[ID, PLAN, ACHIEVEMENT])

# Aggregate by ID
result = (
    df.groupby(ID, as_index=False)
    [[PLAN, ACHIEVEMENT]]
    .sum()
)

# ==========================================
# PERFORMANCE CALCULATIONS
# ==========================================

result["Achievement_Percentage"] = (
    result[ACHIEVEMENT]
    .div(result[PLAN].where(result[PLAN] != 0))
    * 100
)

result["Performance_Gap"] = (
    result[ACHIEVEMENT] - result[PLAN]
)

result["Remaining_Plan"] = (
    result[PLAN] - result[ACHIEVEMENT]
).clip(lower=0)

result["Performance_Status"] = result.apply(
    lambda r: (
        "Match or Above Plan"
        if r[ACHIEVEMENT] >= r[PLAN]
        else "Below Plan"
    ),
    axis=1
)

# ==========================================
# OVERALL KPI
# ==========================================

total_plan = result[PLAN].sum()
total_achievement = result[ACHIEVEMENT].sum()

overall_percentage = (
    total_achievement / total_plan * 100
    if total_plan != 0 else 0
)

above_count = (
    result["Performance_Status"] == "Match or Above Plan"
).sum()

below_count = (
    result["Performance_Status"] == "Below Plan"
).sum()

# ==========================================
# DASHBOARD METRICS
# ==========================================

st.divider()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Six-Month Plan", f"{total_plan:,.2f}")
c2.metric("Five-Month Achievement", f"{total_achievement:,.2f}")
c3.metric("Achievement %", f"{overall_percentage:,.2f}%")
c4.metric("Performance Gap", f"{total_achievement-total_plan:,.2f}")

c5, c6, c7 = st.columns(3)

c5.metric("Total IDs", f"{len(result):,}")
c6.metric("Match / Above Plan", f"{above_count:,}")
c7.metric("Below Plan", f"{below_count:,}")

st.divider()

# ==========================================
# PERFORMANCE FILTERS
# ==========================================

st.subheader("ID-Level Performance")

col1, col2 = st.columns(2)

with col1:
    search = st.text_input("Search ID")

with col2:
    status_filter = st.selectbox(
        "Performance Status",
        [
            "All",
            "Match or Above Plan",
            "Below Plan"
        ]
    )

filtered = result.copy()

if search:
    filtered = filtered[
        filtered[ID].str.contains(
            search, case=False, na=False
        )
    ]

if status_filter != "All":
    filtered = filtered[
        filtered["Performance_Status"] == status_filter
    ]

# ==========================================
# GREEN AND RED FORMATTING
# ==========================================

def highlight_status(row):

    if row["Performance_Status"] == "Match or Above Plan":
        color = "background-color: #C6EFCE; color: #006100"
    else:
        color = "background-color: #FFC7CE; color: #9C0006"

    return [
        color if col == "Performance_Status" else ""
        for col in row.index
    ]

st.dataframe(
    filtered.style
    .apply(highlight_status, axis=1)
    .format({
        PLAN: "{:,.2f}",
        ACHIEVEMENT: "{:,.2f}",
        "Achievement_Percentage": "{:,.2f}%",
        "Performance_Gap": "{:,.2f}",
        "Remaining_Plan": "{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

# ==========================================
# CHARTS
# ==========================================

st.divider()
st.subheader("Plan vs Achievement by ID")

chart_data = result.head(30)

fig = px.bar(
    chart_data,
    x=ID,
    y=[PLAN, ACHIEVEMENT],
    barmode="group",
    title="Six-Month Plan vs Five-Month Achievement",
    labels={
        "value": "Amount",
        "variable": "Performance"
    }
)

st.plotly_chart(fig, use_container_width=True)

# Achievement percentage ranking
st.subheader("Achievement Percentage Ranking")

ranking = result.sort_values(
    "Achievement_Percentage",
    ascending=False
)

fig2 = px.bar(
    ranking.head(30),
    x=ID,
    y="Achievement_Percentage",
    color="Performance_Status",
    color_discrete_map={
        "Match or Above Plan": "green",
        "Below Plan": "red"
    },
    title="Top 30 IDs by Achievement Percentage"
)

fig2.add_hline(
    y=100,
    line_dash="dash",
    annotation_text="100% Target"
)

st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# EXCEL EXPORT
# ==========================================

output = BytesIO()

with pd.ExcelWriter(output, engine="openpyxl") as writer:
    result.to_excel(
        writer,
        sheet_name="ID_Performance",
        index=False
    )

st.download_button(
    label="📥 Download Performance Report",
    data=output.getvalue(),
    file_name="EGSA2027_Half_Year_Performance.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

# ==========================================
# FOOTER
# ==========================================

st.divider()
st.caption(
    "EGSA2027 | GitHub Connected Data | "
    "Data refresh interval: 5 minutes"
)
