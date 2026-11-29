# SAVE FIGURES
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({"hours": [1, 2, 3, 4, 5], "marks": [35, 42, 50, 61, 75]})

sns.scatterplot(data=df, x="hours", y="marks")
plt.title("Study Hours vs Marks")
plt.tight_layout()

# Saves in the current working directory.
plt.savefig("study_hours_vs_marks.png", dpi=300, bbox_inches="tight")
plt.savefig("study_hours_vs_marks.pdf", bbox_inches="tight")
plt.show()
