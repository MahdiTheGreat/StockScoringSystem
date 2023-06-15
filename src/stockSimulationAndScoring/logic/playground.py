from main import runner
from datetime import datetime,date,timedelta
import yfinance
from yahoo_fin import stock_info as si
from alpha_vantage.timeseries import TimeSeries
import pandas as pd
from re import IGNORECASE,match
from src.trydjango.settings import BASE_DIR
from math import floor

# this is used to simulate date input
#the end date is not counted


# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':365},
#           "long-term": {"window":252,'interval':'1day','period':5*365}}
# period is always in days because that's how most api's are configured due to making caching easier
# list_of_symbols = ['QQQM','PEP','COST','MSFT','FANG','BKNG','AAPL']

# start_date = datetime.strptime('2021-01-05', '%Y-%m-%d').date()
# end_date = datetime.strptime('2021-01-06', '%Y-%m-%d').date()
# delta = end_date - start_date
# if delta<=timedelta(days=0):
#     print('error')

stats=runner(list_of_symbols=['PEP'],profile={"long-term": {"window":100,'interval':'1day','period':365}},
                end_date=date(2023, 6, 5),precision=4,save_plot=True,simulation=True,comment=True,return_csv=False)
print(stats)







