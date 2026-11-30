import pandas as pd, numpy as np
r=np.random.default_rng(4); n=120
df=pd.DataFrame({'Student_ID':range(n),'Name':['Student_'+str(i) for i in range(n)],'Gender':r.choice(['Male','Female','Other'],n),'Department':r.choice(['Science','Commerce','Arts','Computer'],n),'Attendance':r.integers(55,101,n),'Maths':r.integers(25,101,n),'Science':r.integers(25,101,n),'English':r.integers(25,101,n),'Computer':r.integers(25,101,n),'Assignment_Score':r.integers(25,101,n),'Internal_Score':r.integers(25,101,n),'Final_Exam':r.integers(25,101,n)})
df.loc[2,df.columns[-1]]=np.nan
df=pd.concat([df,df.iloc[[0]]]); df.to_csv('student_performance.csv',index=False)

