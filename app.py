import pandas as pd

# Load Excel file
df = pd.read_excel("EGSA2027.xlsx")

# Calculate performance status
df["Performance_Status"] = df.apply(
    lambda row: "Match or Above Plan"
    if row["EGSA2027_Half_Year_achievement"] >= row["EGSA2027_Half_Year_plan"]
    else "Below Plan",
    axis=1
)

# Apply conditional formatting
def highlight_performance(row):
    if row["Performance_Status"] == "Match or Above Plan":
        return ["background-color: lightgreen; color: black"] * len(row)
    else:
        return ["background-color: lightcoral; color: black"] * len(row)

# Display colored results
display(df.style.apply(highlight_performance, axis=1))

# Export results
df.to_excel("EGSA2027_Performance_Result.xlsx", index=False)