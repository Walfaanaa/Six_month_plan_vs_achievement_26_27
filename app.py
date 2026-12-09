import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(
    page_title="EGSA2027 Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("EGSA2027 Half-Year Plan vs Achievement")
st.caption("Individual ID performance monitoring")

PLAN = "EGSA2027_Half_Year_plan"
ACHIEVEMENT = "EGSA2027_Half_Year_achievement"
ID = "id"

uploaded_file = st.file_uploader(
    "Upload your Excel or CSV file",
    type=["xlsx", "xls", "csv"]
)

if uploaded_file:

    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        required = [ID, PLAN, ACHIEVEMENT]

        missing = [c for c in required if c not in df.columns]

        if missing:
            st.error(f"Missing columns: {missing}")
            st.stop()

        # Prepare data
        df = df[required].copy()

        df[PLAN] = pd.to_numeric(df[PLAN], errors="coerce")
        df[ACHIEVEMENT] = pd.to_numeric(
            df[ACHIEVEMENT], errors="coerce"
        )

        df = df.dropna(subset=[ID, PLAN, ACHIEVEMENT])

        # Aggregate data per ID
        result = (
            df.groupby(ID, as_index=False)
            [[PLAN, ACHIEVEMENT]]
            .sum()
        )

        # Calculate performance
        result["Achievement_Percentage"] = (
            result[ACHIEVEMENT]
            .div(result[PLAN].where(result[PLAN] != 0))
            .mul(100)
        )

        result["Performance_Gap"] = (
            result[ACHIEVEMENT] - result[PLAN]
        )

        result["Performance_Status"] = result.apply(
            lambda r: (
                "Match or Above Plan"
                if r[ACHIEVEMENT] >= r[PLAN]
                else "Below Plan"
            ),
            axis=1
        )

        # Overall metrics
        total_plan = result[PLAN].sum()
        total_achievement = result[ACHIEVEMENT].sum()

        overall_percentage = (
            total_achievement / total_plan * 100
            if total_plan != 0 else 0
        )

        achieved_ids = (
            result["Performance_Status"]
            == "Match or Above Plan"
        ).sum()

        below_ids = (
            result["Performance_Status"]
            == "Below Plan"
        ).sum()

        st.divider()

        # KPI dashboard
        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Half-Year Plan",
            f"{total_plan:,.2f}"
        )

        c2.metric(
            "Total Achievement",
            f"{total_achievement:,.2f}"
        )

        c3.metric(
            "Overall Achievement",
            f"{overall_percentage:,.2f}%"
        )

        c4.metric(
            "Performance Gap",
            f"{total_achievement - total_plan:,.2f}"
        )

        st.divider()

        c5, c6, c7 = st.columns(3)

        c5.metric("Total IDs", f"{len(result):,}")
        c6.metric("Match or Above Plan", f"{achieved_ids:,}")
        c7.metric("Below Plan", f"{below_ids:,}")

        # Search and filter
        st.subheader("ID-Level Performance")

        search = st.text_input("Search ID")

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
                filtered[ID].astype(str)
                .str.contains(search, case=False, na=False)
            ]

        if status_filter != "All":
            filtered = filtered[
                filtered["Performance_Status"] == status_filter
            ]

        # Conditional formatting
        def color_status(row):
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
            .apply(color_status, axis=1)
            .format({
                PLAN: "{:,.2f}",
                ACHIEVEMENT: "{:,.2f}",
                "Achievement_Percentage": "{:,.2f}%",
                "Performance_Gap": "{:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        # Performance chart
        st.subheader("Plan vs Achievement by ID")

        chart_data = result.head(30).copy()

        fig = px.bar(
            chart_data,
            x=ID,
            y=[PLAN, ACHIEVEMENT],
            barmode="group",
            title="Half-Year Plan vs Achievement",
            labels={"value": "Amount", "variable": "Indicator"}
        )

        st.plotly_chart(fig, use_container_width=True)

        # Download Excel
        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:
            result.to_excel(
                writer,
                sheet_name="ID_Performance",
                index=False
            )

        st.download_button(
            "Download Performance Report (Excel)",
            data=output.getvalue(),
            file_name="EGSA2027_Half_Year_Performance.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        st.error(f"Error processing file: {e}")

else:
    st.info("Upload your Excel or CSV file to start performance analysis.")
