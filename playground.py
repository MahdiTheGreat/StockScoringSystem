
import pandas as pd
import numpy as np
price_data = {"Open": [2, 4, 7], "Close": [3, 5, 8], "Low": [1, 3, np.nan], "High": [4, 6, 9]}
df = {'Date': ["2007-07-01", "2007-07-02", "2007-07-03"], **price_data}
df = pd.DataFrame(df)
df.index = pd.DatetimeIndex(df['Date'])
df["averages"]=df.mean(axis=1,numeric_only=True)
pass

