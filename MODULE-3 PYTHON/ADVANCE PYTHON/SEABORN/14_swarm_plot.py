# SWARM PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "class": ["A"] * 7 + ["B"] * 7,
    "marks": [45, 48, 50, 52, 55, 58, 60, 35, 42, 55, 65, 70, 72, 80]
})

# Swarm plot tries to prevent points from overlapping. It can be slow for large data.
sns.swarmplot(data=df, x="class", y="marks", size=6)
plt.title("Non-overlapping Marks by Class")


plt.tight_layout()
plt.show()
