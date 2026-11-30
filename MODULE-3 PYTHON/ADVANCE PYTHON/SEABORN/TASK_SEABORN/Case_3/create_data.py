import pandas as pd, numpy as np
r=np.random.default_rng(3); n=120
a=pd.to_datetime(r.choice(pd.date_range('2025-01-01',periods=180),n)); s=r.integers(1,16,n); df=pd.DataFrame({'Patient_ID':range(n),'Age':r.integers(1,90,n),'Gender':r.choice(['Male','Female','Other'],n),'Department':r.choice(['Cardiology','Orthopedics','Pediatrics','General'],n),'Admission_Date':a,'Discharge_Date':a+pd.to_timedelta(s,unit='D'),'Diagnosis':r.choice(['Fever','Fracture','Diabetes','Infection'],n),'Treatment_Cost':r.integers(3000,150000,n),'Stay_Days':s,'Payment_Mode':r.choice(['Insurance','Cash','Card'],n)})
df.loc[2,df.columns[-1]]=np.nan
df=pd.concat([df,df.iloc[[0]]]); df.to_csv('hospital_data.csv',index=False)

