# CATPLOT: figure-level interface for categorical charts
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Mon", "Tue", "Wed", "Thu", "Fri"],
    "sales": [10, 12, 9, 15, 18, 11, 13, 10, 16, 20],
    "team": ["A"] * 5 + ["B"] * 5
})

sns.catplot(data=df, x="day", y="sales", hue="team", kind="bar", errorbar=None)
plt.show()
