# SEABORN — Complete Learning Folder

A practical, beginner-to-advanced Seaborn learning project. Each topic has its own Python file.
Examples use small, locally-created Pandas DataFrames, so most files do not need an internet connection.

## 1. What is Seaborn?
Seaborn is a Python statistical data-visualization library built on Matplotlib. It works naturally with Pandas DataFrames and makes it easier to create informative statistical charts.

## 2. Installation

Open the VS Code terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
```

Or install directly:

```bash
python -m pip install seaborn pandas numpy matplotlib scipy
```

Check installation:

```bash
python -c "import seaborn as sns; print(sns.__version__)"
```

If VS Code says `No module named seaborn`, install it using the same Python interpreter selected in VS Code:
`python -m pip install seaborn`

## 3. Folder map

| File | Topic |
|---|---|
| `00_seaborn_introduction.py` | Introduction, imports, first chart |
| `01_installation_and_version.py` | Installation checks and versions |
| `02_dataframe_basics.py` | DataFrame preparation and missing values |
| `03_bar_plot.py` | Bar plot / estimate comparison |
| `04_count_plot.py` | Count plot |
| `05_histogram.py` | Histogram |
| `06_kde_plot.py` | KDE / density plot |
| `07_ecdf_plot.py` | ECDF plot |
| `08_scatter_plot.py` | Scatter plot |
| `09_line_plot.py` | Line plot |
| `10_regression_plot.py` | Regression plot |
| `11_box_plot.py` | Box plot and outliers |
| `12_violin_plot.py` | Violin plot |
| `13_strip_plot.py` | Strip plot |
| `14_swarm_plot.py` | Swarm plot |
| `15_heatmap.py` | Correlation heatmap |
| `16_pairplot.py` | Pairwise relationships |
| `17_jointplot.py` | Joint distribution |
| `18_catplot.py` | Categorical plot overview |
| `19_relplot.py` | Relational plot overview |
| `20_displot.py` | Distribution plot overview |
| `21_pairgrid_facetgrid.py` | PairGrid and FacetGrid |
| `22_style_and_theme.py` | Themes, styles, context |
| `23_color_palettes.py` | Color palettes |
| `24_annotations_and_labels.py` | Titles, labels, annotations |
| `25_save_figures.py` | Save charts to files |
| `26_seaborn_objects_api.py` | New objects interface |
| `27_real_world_eda.py` | Mini exploratory data analysis |
| `28_practice_tasks.py` | Practice questions |

## 4. How to run

Run one file at a time:

```bash
python 03_bar_plot.py
```

Charts open in a Matplotlib window. Close the window to finish the script.

## 5. Important chart-selection guide

- Compare a numeric measure across categories: bar plot or box plot.
- Count records in categories: count plot.
- See the shape of one numeric variable: histogram, KDE, or ECDF.
- Examine a relationship between two numeric variables: scatter plot.
- Show a value changing over time: line plot.
- Compare distributions and spot outliers: box plot or violin plot.
- Explore correlations among numeric columns: heatmap or pairplot.

## 6. Notes
- `barplot` normally displays an estimated statistic (mean by default), not raw row counts. Use `countplot` for counts.
- `load_dataset()` can download example datasets and may require internet access. The core examples in this folder generate their own data.
- Seaborn draws charts using Matplotlib; `plt.show()` displays them in normal Python scripts.
- Learn the chart's meaning, not just its syntax. A misleading chart is still misleading even if it looks attractive.

Official learning resources:
- Installation: https://seaborn.pydata.org/installing.html
- Tutorial: https://seaborn.pydata.org/tutorial.html
- API reference: https://seaborn.pydata.org/api.html
