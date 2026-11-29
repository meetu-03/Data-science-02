# BOX PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "department": ["IT"] * 6 + ["Sales"] * 6,
    "salary": [30000, 32000, 35000, 40000, 42000, 90000, 22000, 25000, 27000, 28000, 30000, 50000]
})

# Box plots show median, quartiles, spread, and potential outliers.
sns.boxplot(data=df, x="department", y="salary", hue="department", legend=False)
plt.title("Salary Spread by Department")


plt.tight_layout()
plt.show()
