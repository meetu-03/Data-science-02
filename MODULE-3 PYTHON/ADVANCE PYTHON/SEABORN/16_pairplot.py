# PAIRPLOT
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "sepal_length": [5.1, 4.9, 4.7, 6.0, 6.4, 6.9, 5.5, 5.7, 6.3],
    "sepal_width": [3.5, 3.0, 3.2, 2.2, 2.9, 3.1, 2.3, 2.8, 3.3],
    "petal_length": [1.4, 1.4, 1.3, 4.0, 4.3, 4.9, 4.0, 4.5, 6.0],
    "species": ["setosa"] * 3 + ["versicolor"] * 3 + ["virginica"] * 3
})

sns.pairplot(df, hue="species", diag_kind="hist")
plt.show()
