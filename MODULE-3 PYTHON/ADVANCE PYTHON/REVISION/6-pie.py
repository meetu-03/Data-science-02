import pandas as pd
import matplotlib.pyplot as plt

emp = {
    "name": ["meetu", "raj", "faiz", "het", "brijesh", "mishri", "forum"],
    "salary": [12000, 45000, 47000, 52000, 36000, 45000, 47000]
}

df = pd.DataFrame(emp)

# Filter salary greater than 30000
result = df[df["salary"] > 30000]

# Pie Chart
plt.pie(
    result["salary"],
    labels=result["name"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Employees Salary Greater Than 30000")
plt.show()