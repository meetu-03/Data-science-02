import pandas as pd
import numpy as np

# Load data
df = pd.read_csv('student_performance.csv')

print(df.head())
print(df.info())
print(df.isnull().sum())
print('Duplicate rows:', df.duplicated().sum())

df = df.drop_duplicates()

# Convert date columns
for column in df.columns:
    if 'Date' in column:
        df[column] = pd.to_datetime(df[column])

# Fill missing number values
number_columns = df.select_dtypes(include='number').columns
for column in number_columns:
    df[column] = df[column].fillna(df[column].median())

# Case 1
if 'Sales' in df.columns:
    df['Final_Sales'] = df['Sales'] * (1 - df['Discount'] / 100)

# Case 2
if 'Amount' in df.columns:
    df['Age_Group'] = pd.cut(df['Age'], bins=[0, 25, 40, 60, 100], labels=['18-25', '26-40', '41-60', '60+'])

# Case 3
if 'Treatment_Cost' in df.columns:
    df['Stay_Days_Calculated'] = (df['Discharge_Date'] - df['Admission_Date']).dt.days
    df['Age_Group'] = pd.cut(df['Age'], bins=[0, 18, 40, 60, 100], labels=['Child', 'Young', 'Middle', 'Senior'])

# Case 4
if 'Attendance' in df.columns:
    marks = ['Maths', 'Science', 'English', 'Computer', 'Assignment_Score', 'Internal_Score', 'Final_Exam']
    for column in marks:
        df[column] = df[column].fillna(df[column].median())
    df['Total_Marks'] = df[marks].sum(axis=1)
    df['Average_Marks'] = df[marks].mean(axis=1)
    df['Result'] = np.where(df['Average_Marks'] >= 40, 'Pass', 'Fail')

# Case 5
if 'Purchase_Price' in df.columns:
    df['Selling_Price'] = df['Selling_Price'].fillna(df['Selling_Price'].median())
    df['Profit_Per_Unit'] = df['Selling_Price'] - df['Purchase_Price']
    df['Total_Revenue'] = df['Selling_Price'] * df['Units_Sold']
    df['Total_Profit'] = df['Profit_Per_Unit'] * df['Units_Sold']
    df['Return_Rate'] = df['Returned_Units'] / df['Units_Sold']
    df['Stock_Status'] = np.where(df['Stock_Quantity'] == 0, 'Out of Stock', np.where(df['Stock_Quantity'] < df['Reorder_Level'], 'Low Stock', 'Sufficient Stock'))

df.to_csv('cleaned_student_performance.csv', index=False)
print('Cleaned data saved')
