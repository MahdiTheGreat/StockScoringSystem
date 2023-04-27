from yfinance import download,Ticker
from pandas import read_csv
from ScoringSystem import ScoringSystem
from datetime import date,timedelta
delta = timedelta(days=360)
#end and start are not counted in
end = date.today()
start=str(end-delta)
end=str(end)

# def interval_period_checker(interval,period):
#     if interval==""

window = 90
list_of_tickers = ['^GSPC','T','KO','MSFT','WM','GM','AAPL']
stats={}

for ticker in list_of_tickers:
    ticker_api = Ticker(ticker)
    price_data = download(ticker, start=start, end=end, interval='1d')
    backtest = ScoringSystem(min_rrr=1, backtest_window=window, balance=10000, commission=0, min_position=0.001)
    stats[ticker]=backtest.start(input_data=price_data)
print(stats)







# price_data.to_csv('price_data.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
