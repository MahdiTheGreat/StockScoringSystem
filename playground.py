
import pandas as pd

price_data = {"Open": [2, 4, 7, 10], "Close": [3, 5, 8, 11], "Low": [1, 3, 6, 9], "High": [4, 6, 9, 12]}
price_data = pd.DataFrame(price_data)

def price_change(window_priceData):
    temp=list(window_priceData)
    max_length = len(temp)-1
    return temp[max_length] - temp[max_length-1]



temp=list(price_data.iloc[:]['Close'].rolling(window=2).apply(price_change,raw=False).dropna())
pass