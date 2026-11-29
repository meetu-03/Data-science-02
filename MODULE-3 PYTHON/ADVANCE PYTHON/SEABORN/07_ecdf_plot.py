# ECDF PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({"marks": [35, 42, 48, 51, 55, 58, 62, 65, 68, 70, 74, 78, 82, 88, 91]})

# ECDF shows the proportion of observations at or below each value.
sns.ecdfplot(data=df, x="marks")
plt.title("Cumulative Distribution of Marks")
plt.ylabel("Proportion")


plt.tight_layout()
plt.show()
