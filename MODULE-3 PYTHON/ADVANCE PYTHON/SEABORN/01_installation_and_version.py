# INSTALLATION AND VERSION CHECK
# Terminal command: python -m pip install seaborn pandas numpy matplotlib scipy

import sys
import seaborn as sns
import pandas as pd
import numpy as np
import matplotlib

print("Python executable:", sys.executable)
print("Python version:", sys.version)
print("Seaborn version:", sns.__version__)
print("Pandas version:", pd.__version__)
print("NumPy version:", np.__version__)
print("Matplotlib version:", matplotlib.__version__)

# If import fails, install into the interpreter shown by sys.executable:
# python -m pip install seaborn
