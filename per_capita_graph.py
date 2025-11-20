import pandas as pd
import matplotlib.pyplot as plt

# Read the CSV file
df = pd.read_csv("wealth_data.csv")

df["Date"] = pd.PeriodIndex(df["Date"].str.replace(":", ""), freq="Q")
df = df.sort_values(["Date", "Category"])

# -----------------------------------------------------------
# CALCULATE PER-CAPITA WEALTH
# -----------------------------------------------------------
# Assuming total US population of ~330 million in 2025
# Distribution: Top 1% = 3.3M, Next 9% = 29.7M, Next 40% = 132M, Bottom 50% = 165M

population_shares = {
    "Top 1% class": 0.01,
    "Next9": 0.09,
    "Middle class": 0.40,
    "Bottom50": 0.50
}

# Calculate per-capita wealth (divide by population percentage)
df["Per_Capita_Wealth"] = df.apply(
    lambda row: row["Net worth"] / population_shares.get(row["Category"], 1.0),
    axis=1
)

# -----------------------------------------------------------
# PLOT PER-CAPITA WEALTH OVER TIME
# -----------------------------------------------------------

plt.figure(figsize=(14, 8))

categories = ["Top 1% class", "Next9", "Middle class", "Bottom50"]
colors = ["blue", "purple", "red", "green"]

for cat, color in zip(categories, colors):
    subset = df[df["Category"] == cat]
    if not subset.empty:
        # Apply smoothing
        smooth_data = subset.set_index("Date")["Per_Capita_Wealth"].rolling(window=4, center=True).mean()
        x = smooth_data.index.to_timestamp()
        y = smooth_data.values
        plt.plot(x, y, label=cat, color=color, linewidth=2.5)

plt.title("Per-Capita Wealth by Class Over Time (Smoothed)", fontsize=14, fontweight='bold')
plt.xlabel("Date", fontsize=12)
plt.ylabel("Average Wealth Per Person ($)", fontsize=12)
plt.legend(fontsize=11, loc='upper left')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

# -----------------------------------------------------------
# PLOT WEALTH RATIO (NORMALIZED TO MIDDLE CLASS)
# -----------------------------------------------------------

plt.figure(figsize=(14, 8))

# Pivot to get per-capita wealth by category
wealth_pivot = df.pivot_table(index="Date", columns="Category", values="Per_Capita_Wealth")

# Normalize to middle class (divide all values by middle class value)
for cat in categories:
    if cat in wealth_pivot.columns and "Middle class" in wealth_pivot.columns:
        ratio = wealth_pivot[cat] / wealth_pivot["Middle class"]
        ratio_smooth = ratio.rolling(window=4, center=True).mean()
        
        x = ratio_smooth.index.to_timestamp()
        y = ratio_smooth.values
        
        color = dict(zip(categories, colors))[cat]
        plt.plot(x, y, label=f"{cat} (relative to Middle class)", color=color, linewidth=2.5)

plt.axhline(y=1.0, color='black', linestyle='--', linewidth=1, alpha=0.5, label='Middle class baseline')
plt.title("Per-Capita Wealth Relative to Middle Class", fontsize=14, fontweight='bold')
plt.xlabel("Date", fontsize=12)
plt.ylabel("Ratio (Middle class = 1.0)", fontsize=12)
plt.legend(fontsize=11, loc='upper left')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

# Print latest statistics
latest_date = df["Date"].max()
latest_data = df[df["Date"] == latest_date]

print(f"\nPER-CAPITA WEALTH AS OF {latest_date}")
print("="*60)
for cat in categories:
    if cat in latest_data["Category"].values:
        per_cap = latest_data[latest_data["Category"] == cat]["Per_Capita_Wealth"].values[0]
        print(f"{cat:20s}: ${per_cap:,.0f} per person")

print("\n" + "="*60)
print("WEALTH MULTIPLES (compared to Middle class per-capita)")
print("="*60)
middle_per_cap = latest_data[latest_data["Category"] == "Middle class"]["Per_Capita_Wealth"].values[0]
for cat in categories:
    if cat in latest_data["Category"].values:
        per_cap = latest_data[latest_data["Category"] == cat]["Per_Capita_Wealth"].values[0]
        multiple = per_cap / middle_per_cap
        print(f"{cat:20s}: {multiple:.1f}x")
