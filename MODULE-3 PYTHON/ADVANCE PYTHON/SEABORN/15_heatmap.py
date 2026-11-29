# HEATMAP
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "sales": [100, 120, 130, 150, 170, 190],
    "advertising": [10, 12, 13, 15, 17, 20],
    "customers": [20, 22, 25, 28, 31, 35],
    "returns": [2, 3, 2, 4, 3, 5]
})

correlation = df.corr(numeric_only=True)
sns.heatmap(correlation, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1)
plt.title("Correlation Heatmap")


plt.tight_layout()
plt.show()
