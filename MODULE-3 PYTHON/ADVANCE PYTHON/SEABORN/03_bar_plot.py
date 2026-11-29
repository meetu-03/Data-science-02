# BAR PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({
    "department": ["Sales", "Sales", "IT", "IT", "HR", "HR", "Sales", "IT"],
    "salary": [25000, 30000, 45000, 50000, 28000, 32000, 35000, 48000]
})

# barplot shows an estimator (mean by default) for each category.
sns.barplot(data=df, x="department", y="salary", errorbar=None, hue="department", legend=False)
plt.title("Average Salary by Department")
plt.ylabel("Salary")


plt.tight_layout()
plt.show()
