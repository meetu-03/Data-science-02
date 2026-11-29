# VIOLIN PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "class": ["A"] * 8 + ["B"] * 8,
    "marks": [45, 48, 50, 52, 55, 58, 60, 62, 35, 42, 55, 65, 70, 72, 80, 90]
})

sns.violinplot(data=df, x="class", y="marks", hue="class", inner="quart", legend=False)
plt.title("Marks Distribution by Class")


plt.tight_layout()
plt.show()
