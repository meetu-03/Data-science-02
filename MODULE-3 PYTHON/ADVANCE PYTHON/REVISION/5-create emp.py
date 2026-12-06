#create a dic salaries find employeee detail who saary gratertehn 30000
import numpy as np

emp = {
    "name": np.array(["meetu", "raj", "faiz", "het", "brijesh", "mishri", "forum"]),
    "salary": np.array([12000, 45000, 47000, 52000, 36000, 45000, 47000])
}

result = emp["salary"] > 30000

print(emp["name"][result])
print(emp["salary"][result])