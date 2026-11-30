import pandas as pd

df = pd.read_csv('cleaned_hospital_data.csv')

print('Total patients:', len(df))
print('Department patient count:')
print(df['Department'].value_counts())
print('Average treatment cost:')
print(df.groupby('Department')['Treatment_Cost'].mean())
print('Most common diagnosis:', df['Diagnosis'].mode()[0])
print('Average stay:', df['Stay_Days_Calculated'].mean())
print('Cost and stay relation:')
print(df[['Treatment_Cost', 'Stay_Days_Calculated']].corr())
