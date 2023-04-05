from yfinance import download
from pandas import read_csv
from ScoringSystem import ScoringSystem

# list_of_tickers = ['^GSPC','AMZN','KO','MSFT']
price_data = download('MSFT', period="1y")
price_data.to_csv('price_data.csv')
data = read_csv('price_data.csv', parse_dates=True, index_col=0)
window = 60
backtest = ScoringSystem(min_rrr=1, backtest_window=window, balance=10000, commission=0, min_position=0.001)
stats = backtest.start(input_data=data)
print(stats)