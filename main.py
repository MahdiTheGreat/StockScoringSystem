from yfinance import download,Ticker
from pandas import DataFrame
from ScoringSystem import ScoringSystem
from datetime import date,timedelta

# profiles={"short-term": {"window":390,'interval':'60m','period':7},
#           "medium-term": {"window":410,'interval':'60m','period':252},
#           "long-term": {"window":252,'interval':'1d','period':5*252}}

profiles={"long-term": {"window":252,'interval':'1d','period':5*252}}

# list_of_tickers = ['^IXIC','PEP','COST','MSFT','FANG','BKNG','AAPL']
list_of_tickers = ['PEP']
stats={}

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
      backtest = ScoringSystem(min_rrr=1, backtest_window=profiles[profile]['window'], balance=10000, commission=0, min_position=0.001)
      stats[ticker]=backtest.start(input_data=price_data)
 print(stats)

 stats=DataFrame.from_dict(stats)
 print(stats)
 print(stats["spearmanr"].mean())

# price_data.to_csv('price_data.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
