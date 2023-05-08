from pandas import DataFrame
from ScoringSystem import ScoringSystem
from datetime import date,timedelta
from alpha_vantage.timeseries import TimeSeries
from yfinance import download,Ticker
from data_adaptor import alpha_vantage_output_standardized,alpha_vantage_api_handler,yahoo_finance_output_standardized

# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':252},
#           "long-term": {"window":252,'interval':'1day','period':5*252}}

# list_of_symbols = ['COMP','PEP','COST','MSFT','FANG','BKNG','AAPL']
list_of_symbols = ['NDX']

profile={"window":252,'interval':'1day','period':5*252}
stats={}

# end is not counted in
end = date.today()
delta=timedelta(days=profile['period'])
start=end-delta
#time delta only has days because days is more standard
# as opposed to months,where it's sometimes 30 days and sometimes 31 days

for symbol in list_of_symbols:
    price_data=alpha_vantage_api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV',output_format='csv'),symbol=symbol,start=start,end=end,interval=profile['interval'])
    #output is csv because of an issue with the api
    price_data=alpha_vantage_output_standardized(price_data)
    print()
    # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
    if price_data is None:
        print("error downloading")
    else:
     # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
     backtest = ScoringSystem(min_rrr=1, backtest_window=profile['window'], balance=10000, commission=0, precision=3)
     stats[symbol]=backtest.start(input_data=price_data)


# print(stats.loc["spearmanr"].mean())
# stats.to_csv('stats.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
