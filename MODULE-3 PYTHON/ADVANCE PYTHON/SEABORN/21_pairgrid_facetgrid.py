# PAIRGRID AND FACETGRID
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "x": [1, 2, 3, 4, 5, 6, 7, 8],
    "y": [2, 4, 5, 4, 7, 8, 9, 11],
    "group": ["A", "A", "A", "A", "B", "B", "B", "B"]
})

# FacetGrid creates separate panels by category.
grid = sns.FacetGrid(df, col="group", height=3)
grid.map_dataframe(sns.scatterplot, x="x", y="y")
grid.set_axis_labels("X value", "Y value")
plt.show()

# PairGrid is useful when choosing different plot types for grid sections.
grid = sns.PairGrid(df, vars=["x", "y"], hue="group")
grid.map_diag(sns.histplot)
grid.map_offdiag(sns.scatterplot)
grid.add_legend()
plt.show()
