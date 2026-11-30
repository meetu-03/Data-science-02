import pandas as pd, numpy as np
r=np.random.default_rng(2); n=120
df=pd.DataFrame({'Transaction_ID':range(n),'Customer_ID':r.integers(1,40,n),'Account_Type':r.choice(['Savings','Current'],n),'Transaction_Date':r.choice(pd.date_range('2025-01-01',periods=180),n),'Transaction_Type':r.choice(['Credit','Debit'],n),'Amount':r.integers(500,50000,n),'Branch':r.choice(['North','South','East','West'],n),'Age':r.integers(18,70,n),'Gender':r.choice(['Male','Female','Other'],n),'Balance':r.integers(1000,200000,n),'Channel':r.choice(['ATM','Online','Mobile','Branch'],n)})
df.loc[2,df.columns[-1]]=np.nan
df=pd.concat([df,df.iloc[[0]]]); df.to_csv('bank_transactions.csv',index=False)

