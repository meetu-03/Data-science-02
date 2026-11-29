# RELPLOT: figure-level interface for relational charts
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "hours": [1, 2, 3, 4, 5, 6, 7, 8],
    "marks": [35, 40, 48, 52, 61, 68, 75, 88],
    "class": ["A", "B"] * 4
})

sns.relplot(data=df, x="hours", y="marks", hue="class", kind="scatter")
plt.show()
