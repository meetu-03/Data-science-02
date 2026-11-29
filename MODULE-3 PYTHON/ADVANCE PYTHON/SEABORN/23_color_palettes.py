# COLOR PALETTES
import seaborn as sns
import matplotlib.pyplot as plt

palette_names = ["deep", "muted", "bright", "pastel", "dark", "colorblind"]

for name in palette_names:
    colors = sns.color_palette(name, 8)
    sns.palplot(colors)
    plt.title(f"Palette: {name}")
    plt.show()

# Other tools: sns.color_palette(), sns.husl_palette(), sns.cubehelix_palette()
