import pandas as pd
import matplotlib.pyplot as plt

# Read the CSV file
df = pd.read_csv("wealth_data.csv")

# df contains your full dataset

df["Date"] = pd.PeriodIndex(df["Date"].str.replace(":", ""), freq="Q")
df = df.sort_values(["Date", "Category"])
# -----------------------------------------------------------
# 3. COMPUTE TOTAL WEALTH PER QUARTER
# -----------------------------------------------------------

df["Total_Wealth"] = df.groupby("Date")["Net worth"].transform("sum")

# -----------------------------------------------------------
# 4. CALCULATE TOP 1% AND MIDDLE CLASS SHARES
# -----------------------------------------------------------

# Top 1% = already combined as "Top 1% class"
top1_sum = (
    df[df["Category"] == "Top 1% class"]
    .groupby("Date")["Net worth"]
    .sum()
)

# Next 9%
next9_sum = (
    df[df["Category"] == "Next9"]
    .groupby("Date")["Net worth"]
    .sum()
)

# Middle class = "Middle class" (which is Next40)
middle_sum = (
    df[df["Category"] == "Middle class"]
    .groupby("Date")["Net worth"]
    .sum()
)

# Bottom 50%
bottom50_sum = (
    df[df["Category"] == "Bottom50"]
    .groupby("Date")["Net worth"]
    .sum()
)

total = df.groupby("Date")["Total_Wealth"].first()

top1_share = (top1_sum / total) * 100
next9_share = (next9_sum / total) * 100
middle_share = (middle_sum / total) * 100
bottom50_share = (bottom50_sum / total) * 100

# -----------------------------------------------------------
# 5. PLOT THE GRAPH
# -----------------------------------------------------------

# Apply rolling average for smoothing (4 quarters = 1 year)
top1_share_smooth = top1_share.rolling(window=4, center=True).mean()
next9_share_smooth = next9_share.rolling(window=4, center=True).mean()
middle_share_smooth = middle_share.rolling(window=4, center=True).mean()
bottom50_share_smooth = bottom50_share.rolling(window=4, center=True).mean()

plt.figure(figsize=(12,7))

plt.plot(
    top1_share_smooth.index.to_timestamp(),
    top1_share_smooth.values,
    label="Top 1% wealth (%)",
    color="blue",
    linewidth=2.5
)

plt.plot(
    next9_share_smooth.index.to_timestamp(),
    next9_share_smooth.values,
    label="Next 9% wealth (%)",
    color="purple",
    linewidth=2.5
)

plt.plot(
    middle_share_smooth.index.to_timestamp(),
    middle_share_smooth.values,
    label="Middle class wealth (%)",
    color="red",
    linewidth=2.5
)

plt.plot(
    bottom50_share_smooth.index.to_timestamp(),
    bottom50_share_smooth.values,
    label="Bottom 50% wealth (%)",
    color="green",
    linewidth=2.5
)

plt.title("Share of all household wealth by quarter")
plt.xlabel("Year")
plt.ylabel("Wealth share (%)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()