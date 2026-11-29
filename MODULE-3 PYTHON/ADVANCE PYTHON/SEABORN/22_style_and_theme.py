# STYLE, THEME, AND CONTEXT
import seaborn as sns
import matplotlib.pyplot as plt

tips = sns.load_dataset("tips")  # May download data the first time; internet may be needed.

# Available styles commonly include: darkgrid, whitegrid, dark, white, ticks
sns.set_theme(style="whitegrid", context="notebook", palette="deep")

sns.scatterplot(data=tips, x="total_bill", y="tip", hue="time")
plt.title("Tips Dataset")
plt.show()

# Other contexts: paper, notebook, talk, poster
# Example: sns.set_context("talk")
