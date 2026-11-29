# DATAFRAME BASICS FOR SEABORN

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "department": ["Sales", "Sales", "IT", "IT", "HR", "HR", "Sales", "IT"],
    "salary": [25000, 30000, 45000, 50000, 28000, 32000, 35000, 48000],
    "experience": [1, 2, 3, 5, 2, 4, 3, 6],
    "gender": ["F", "M", "M", "F", "F", "M", "M", "F"]
})

print(df.head())
print("\\nShape:", df.shape)
print("\\nInfo:")
df.info()
print("\\nMissing values:")
print(df.isnull().sum())
print("\\nSummary:")
print(df.describe(include="all"))

# Example: category-wise average salary
sns.barplot(data=df, x="department", y="salary", errorbar=None)
plt.title("Average Salary by Department")
plt.tight_layout()
plt.show()
