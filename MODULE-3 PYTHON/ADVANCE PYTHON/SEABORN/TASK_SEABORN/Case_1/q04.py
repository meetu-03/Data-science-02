import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv('cleaned_ecommerce_sales.csv')
sns.set_theme(style='whitegrid')

# Histogram
plt.figure(figsize=(8, 5))
df.select_dtypes(include='number').hist(figsize=(12, 8))
plt.tight_layout()
plt.savefig('histograms.png')
plt.show()

# Correlation heatmap
plt.figure(figsize=(8, 6))
sns.heatmap(df.select_dtypes(include='number').corr(), annot=True, cmap='coolwarm')
plt.title('Correlation Heatmap')
plt.tight_layout()
plt.savefig('correlation_heatmap.png')
plt.show()
    