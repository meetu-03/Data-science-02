# REGRESSION PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "study_hours": [1, 2, 3, 4, 5, 6, 7, 8],
    "marks": [35, 40, 48, 52, 61, 68, 75, 88]
})

# regplot adds a fitted regression line and confidence interval.
sns.regplot(data=df, x="study_hours", y="marks")
plt.title("Regression: Study Hours vs Marks")


plt.tight_layout()
plt.show()
