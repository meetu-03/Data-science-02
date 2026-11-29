# HISTOGRAM
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({"marks": [35, 42, 48, 51, 55, 58, 62, 65, 68, 70, 74, 78, 82, 88, 91]})

sns.histplot(data=df, x="marks", bins=7, kde=True)
plt.title("Distribution of Marks")


plt.tight_layout()
plt.show()
