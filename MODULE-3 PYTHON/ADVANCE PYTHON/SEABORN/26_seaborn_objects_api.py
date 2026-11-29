# SEABORN OBJECTS INTERFACE (NEWER DECLARATIVE API)
# This is an alternative to the classic sns.scatterplot / sns.lineplot functions.
import pandas as pd
import seaborn.objects as so
import matplotlib.pyplot as plt

df = pd.DataFrame({
    "hours": [1, 2, 3, 4, 5, 6],
    "marks": [35, 40, 48, 52, 61, 68],
    "group": ["A", "B", "A", "B", "A", "B"]
})

plot = (
    so.Plot(df, x="hours", y="marks", color="group")
    .add(so.Dot())
    .add(so.Line(), so.PolyFit())
    .label(title="Study Hours and Marks")
)
plot.show()
