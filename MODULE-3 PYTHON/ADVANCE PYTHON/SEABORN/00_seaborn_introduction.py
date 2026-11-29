# SEABORN INTRODUCTION
# Seaborn is built on Matplotlib and is useful for statistical data visualization.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Create a small DataFrame
data = pd.DataFrame({
    "study_hours": [1, 2, 3, 4, 5, 6, 7, 8],
    "marks": [35, 40, 48, 52, 61, 68, 75, 88],
    "student": ["A", "B", "C", "D", "E", "F", "G", "H"]
})

sns.set_theme(style="whitegrid")
sns.scatterplot(data=data, x="study_hours", y="marks", s=100)
plt.title("Study Hours vs Marks")
plt.xlabel("Study Hours")
plt.ylabel("Marks")
plt.tight_layout()
plt.show()
