import pandas as pd, numpy as np
r=np.random.default_rng(5); n=120
df=pd.DataFrame({'Product_ID':range(n),'Product_Name':['Product_'+str(i) for i in range(n)],'Category':r.choice(['Food','Clothing','Electronics','Home'],n),'Supplier':r.choice(['Supplier_A','Supplier_B','Supplier_C'],n),'Purchase_Price':r.integers(100,5000,n),'Selling_Price':r.integers(150,7000,n),'Stock_Quantity':r.integers(0,500,n),'Units_Sold':r.integers(10,300,n),'Reorder_Level':r.integers(50,150,n),'Warehouse':r.choice(['Delhi','Mumbai','Pune'],n),'Order_Date':r.choice(pd.date_range('2025-01-01',periods=180),n),'Returned_Units':r.integers(0,20,n)})
df.loc[2,df.columns[-1]]=np.nan
df=pd.concat([df,df.iloc[[0]]]); df.to_csv('retail_inventory.csv',index=False)

