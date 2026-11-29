# COUNT PLOT
# Run this file independently. Data is created locally.

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")


df = pd.DataFrame({"department": ["IT", "Sales", "IT", "HR", "Sales", "IT", "HR", "IT"]})

# countplot counts how many rows belong to each category.
sns.countplot(data=df, x="department", hue="department", legend=False)
plt.title("Number of Employees by Department")
plt.ylabel("Employee Count")


plt.tight_layout()
plt.show()
