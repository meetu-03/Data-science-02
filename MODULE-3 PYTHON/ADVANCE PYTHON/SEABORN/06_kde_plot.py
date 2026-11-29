# KDE PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({"salary": [22000, 25000, 27000, 28000, 30000, 32000, 35000, 38000, 42000, 48000, 52000]})

# KDE estimates a smooth probability density curve.
sns.kdeplot(data=df, x="salary", fill=True)
plt.title("Salary Density")


plt.tight_layout()
plt.show()
