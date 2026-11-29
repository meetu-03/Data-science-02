# DISPLOT: figure-level interface for distribution charts
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({"score": [32, 40, 45, 48, 50, 52, 55, 58, 60, 62, 65, 70, 75, 80, 88]})

sns.displot(data=df, x="score", kind="hist", kde=True, bins=6)
plt.show()
