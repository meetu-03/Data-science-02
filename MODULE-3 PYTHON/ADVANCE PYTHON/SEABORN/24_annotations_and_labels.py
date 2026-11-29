# TITLES, LABELS, TICKS, AND ANNOTATIONS
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({"month": ["Jan", "Feb", "Mar", "Apr"], "sales": [100, 130, 120, 170]})

ax = sns.barplot(data=df, x="month", y="sales", errorbar=None)
ax.set_title("Quarterly Sales", fontsize=15)
ax.set_xlabel("Month")
ax.set_ylabel("Sales (units)")
ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
plt.tight_layout()
plt.show()
