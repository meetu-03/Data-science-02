import pandas as pd

df = pd.read_csv('cleaned_bank_transactions.csv')

print('Credit total:')
print(df[df['Transaction_Type'] == 'Credit']['Amount'].sum())
print('Debit total:')
print(df[df['Transaction_Type'] == 'Debit']['Amount'].sum())
print('Average transaction:', df['Amount'].mean())
print('Branch transaction count:')
print(df['Branch'].value_counts())
print('Popular channel:')
print(df['Channel'].value_counts())
print('Top 10 customers:')
print(df.groupby('Customer_ID')['Amount'].sum().sort_values(ascending=False).head(10))
