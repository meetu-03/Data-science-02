import pandas as pd
import numpy as np


r=np.random.default_rng(1); n=120
df=pd.DataFrame({'Order_ID':range(n),'Customer_ID':r.integers(1,40,n),'Order_Date':r.choice(pd.date_range('2025-01-01',periods=180),n),'Product':r.choice(['Laptop','Phone','Tablet','Headphones','Watch'],n),'Category':r.choice(['Electronics','Accessories','Gadgets'],n),'Quantity':r.integers(1,6,n),'Unit_Price':r.integers(500,50000,n),'Discount':r.integers(0,26,n),'Payment_Mode':r.choice(['UPI','Card','Cash','Net Banking'],n),'City':r.choice(['Delhi','Mumbai','Pune','Bengaluru','Chennai'],n)}); df['Sales']=df.Quantity*df.Unit_Price
df.loc[2,df.columns[-1]]=np.nan
df=pd.concat([df,df.iloc[[0]]]); df.to_csv('ecommerce_sales.csv',index=False)

