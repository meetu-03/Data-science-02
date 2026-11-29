# STRIP PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "class": ["A"] * 7 + ["B"] * 7,
    "marks": [45, 48, 50, 52, 55, 58, 60, 35, 42, 55, 65, 70, 72, 80]
})

sns.stripplot(data=df, x="class", y="marks", jitter=True, size=7)
plt.title("Individual Marks by Class")


plt.tight_layout()
plt.show()
