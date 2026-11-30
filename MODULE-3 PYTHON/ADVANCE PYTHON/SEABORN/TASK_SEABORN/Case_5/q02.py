import pandas as pd

df = pd.read_csv('cleaned_retail_inventory.csv')

print('Inventory value:', (df['Purchase_Price'] * df['Stock_Quantity']).sum())
print('Top products by revenue:')
print(df[['Product_Name', 'Total_Revenue']].sort_values('Total_Revenue', ascending=False).head(10))
print('Category profit:')
print(df.groupby('Category')['Total_Profit'].sum())
print('Supplier product count:')
print(df['Supplier'].value_counts())
print('Products requiring restock:')
print(df[df['Stock_Status'] != 'Sufficient Stock'][['Product_Name', 'Stock_Status']])
