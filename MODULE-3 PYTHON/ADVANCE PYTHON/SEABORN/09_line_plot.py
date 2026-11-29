# LINE PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
    "sales": [12000, 15000, 13500, 18000, 21000, 24000]
})

sns.lineplot(data=df, x="month", y="sales", marker="o")
plt.title("Monthly Sales Trend")


plt.tight_layout()
plt.show()
