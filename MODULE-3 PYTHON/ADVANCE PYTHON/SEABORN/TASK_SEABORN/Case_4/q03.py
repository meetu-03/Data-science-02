import pandas as pd
import numpy as np

df = pd.read_csv('cleaned_student_performance.csv')

number_data = df.select_dtypes(include='number')
values = number_data.iloc[:, 0].to_numpy()

print('Mean:', np.mean(values))
print('Median:', np.median(values))
print('Standard deviation:', np.std(values))
print('Minimum:', np.min(values))
print('Maximum:', np.max(values))
print('25, 50, 75 percentiles:', np.percentile(values, [25, 50, 75]))

normal_values = (values - np.min(values)) / (np.max(values) - np.min(values))
print('Normalized values:')
print(normal_values[:10])
