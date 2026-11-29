# JOINTPLOT: relationship plus marginal distributions
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "study_hours": [1, 2, 3, 4, 5, 6, 7, 8, 4, 6],
    "marks": [35, 40, 48, 52, 61, 68, 75, 88, 57, 72]
})

sns.jointplot(data=df, x="study_hours", y="marks", kind="reg")
plt.show()
