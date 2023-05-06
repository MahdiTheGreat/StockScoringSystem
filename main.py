from pandas import DataFrame
from ScoringSystem import ScoringSystem
from datetime import date,timedelta
from alpha_vantage.timeseries import TimeSeries
from yfinance import download
from data_adaptor import yahoo_finance_output_standardized,alpha_vantage_api_handler,alpha_vantage_output_standardized

# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':252},
#           "long-term": {"window":252,'interval':'1day','period':5*252}}

# list_of_symbols = ['COMP','PEP','COST','MSFT','FANG','BKNG','AAPL']
list_of_symbols = ['PEP']

profile={"window":390,'interval':'1m','period':7}
stats={}

# end is not counted in
end = date(year=2023,month=5,day=6)
delta=timedelta(days=profile['period'])
start=end-delta

for symbol in list_of_symbols:

    # price_data=alpha_vantage_api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV',output_format='pandas', indexing_type='date'),symbol=symbol,start=start,end=end,interval=profile['interval'])
    # price_data=alpha_vantage_output_standardized(price_data)

    price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))

    if price_data.empty:
        print('error downloading')
    else:
     backtest = ScoringSystem(min_rrr=1, backtest_window=profile['window'], balance=10000, commission=0, precision=3)
     stats[symbol]=backtest.start(input_data=price_data)


# print(stats.loc["spearmanr"].mean())
# stats.to_csv('stats.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
