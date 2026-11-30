import pandas as pd

df = pd.read_csv('cleaned_student_performance.csv')

print('Class average:', df['Average_Marks'].mean())
print('Top 10 students:')
print(df[['Name', 'Average_Marks']].sort_values('Average_Marks', ascending=False).head(10))
print('Subject averages:')
print(df[['Maths', 'Science', 'English', 'Computer']].mean())
print('Department averages:')
print(df.groupby('Department')['Average_Marks'].mean())
print('Pass percentage:', (df['Result'] == 'Pass').mean() * 100)
print('Students below 75 attendance:')
print(df[df['Attendance'] < 75][['Name', 'Attendance']])
