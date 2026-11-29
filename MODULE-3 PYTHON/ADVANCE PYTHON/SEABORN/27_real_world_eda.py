# MINI REAL-WORLD EDA: SALES DATA
# EDA = Exploratory Data Analysis
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sales = pd.DataFrame({
    "region": ["West", "East", "North", "South", "West", "East", "North", "South"],
    "product": ["A", "A", "B", "B", "B", "B", "A", "A"],
    "units": [12, 15, 10, 8, 18, 14, 11, 16],
    "price": [100, 100, 150, 150, 150, 150, 100, 100]
})
sales["revenue"] = sales["units"] * sales["price"]

print("First rows:\\n", sales.head())
print("\\nSummary:\\n", sales.describe())
print("\\nRevenue by region:\\n", sales.groupby("region")["revenue"].sum())

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
sns.barplot(data=sales, x="region", y="revenue", estimator="sum", errorbar=None, ax=axes[0])
axes[0].set_title("Revenue by Region")
sns.scatterplot(data=sales, x="units", y="revenue", hue="product", ax=axes[1])
axes[1].set_title("Units vs Revenue")
plt.tight_layout()
plt.show()

# EDA checklist:
# 1. Understand rows, columns, and data types.
# 2. Check missing values and duplicates.
# 3. Inspect numeric summaries and category counts.
# 4. Choose plots that answer a specific question.
# 5. Check outliers and unusual patterns.
# 6. Write a conclusion supported by the data.
