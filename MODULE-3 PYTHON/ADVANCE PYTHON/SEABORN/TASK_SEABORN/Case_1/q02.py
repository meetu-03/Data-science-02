import pandas as pd

df = pd.read_csv('cleaned_ecommerce_sales.csv')

print('Total revenue:', df['Final_Sales'].sum())
print('Total orders:', df['Order_ID'].nunique())
print('Top 5 products:')
print(df.groupby('Product')['Quantity'].sum().sort_values(ascending=False).head())
print('Category revenue:')
print(df.groupby('Category')['Final_Sales'].sum())
print('City revenue:')
print(df.groupby('City')['Final_Sales'].sum())
print('Average order value:', df.groupby('Order_ID')['Final_Sales'].sum().mean())
print('Payment mode:')
print(df['Payment_Mode'].value_counts())
