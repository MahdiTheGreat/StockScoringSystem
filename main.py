from yfinance import download,Ticker
from pandas import read_csv
from ScoringSystem import ScoringSystem
from datetime import date,timedelta

# def interval_period_checker(interval,period):
#     if interval==""

profiles={"short-term": {"window":390,'interval':'1m','period':7}}
    # "long-term": {"window":365,'interval':'1d','period':5*365},
# "long-term": {"window":150,'interval':'1d','period':2*365},
          # "medium-term": {"window":720,'interval':'60m','period':365},

# list_of_tickers = ['^IXIC','PEP','COST','MSFT','FANG','BKNG','AAPL']
list_of_tickers = ['PEP']
stats={key: {} for key in profiles.keys()}

for profile in profiles.keys():
 for ticker in list_of_tickers:
     delta = timedelta(days=profiles[profile]['period'])
     # end and start are not counted in
     end = date.today()
     start = str(end - delta)
     end = str(end)
     ticker_api = Ticker(ticker)
     price_data = download(ticker, start=start, end=end, interval=profiles[profile]['interval'])
     if price_data.empty:
         print('error downloading')
     else:
      pass
      backtest = ScoringSystem(min_rrr=1, backtest_window=profiles[profile]['window'], balance=10000, commission=0, min_position=0.001)
      stats[profile][ticker]=backtest.start(input_data=price_data)
 print(stats)


# price_data.to_csv('price_data.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
