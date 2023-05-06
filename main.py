from pandas import DataFrame
from ScoringSystem import ScoringSystem
from datetime import date,timedelta
from alpha_vantage.timeseries import TimeSeries
from yfinance import download,Ticker


def slice_maker(start):
    end=date.today()
    delta=end-start
    year=1 if delta.year<1 else delta.year
    month=1 if delta.month<1 else delta.month
    return "year{}month{}".format(year,month)

def alpha_vantage_api_handler(ts,symbol,start,end,interval):
    #first interval must be specified and then the time period must be specefied becasue if interval is minutes for example,
    #then minutes must also be included when specfecying time slice but if interval is days, then only days must be considered
    #we must take into account if close prices are adjusted or not.
    delta=end-start
    data, meta_data=None,None
    match interval:
     case "1min"|"5min"|"15min"| "30min"|" 60min":
         if delta.month<1:
          data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='full')
         else:
          data, meta_data=ts.get_intraday_extended(symbol=symbol, interval=interval, slice=slice_maker(start))
     case "1day":
         data, meta_data = ts.get_daily_adjusted(symbol=symbol, outputsize='full')
    return data[(data.index >= str(start)) & (data.index <= str(end))]

def alpha_vantage_output_standardized(data):
    data=data.drop(columns=['5. adjusted close','6. volume', '7. dividend amount','8. split coefficient'])
    return data.rename(columns={"1. open": "Open", "2. high": "High", "3. low": "Low",'4. close':'Close'})

def yahoo_finance_output_standardized(data):
    data=data.drop(columns=['Close','Volume'])
    return data.rename(columns={'Adj Close':'Close'})

# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':252},
#           "long-term": {"window":252,'interval':'1day','period':5*252}}

# list_of_symbols = ['^IXIC','PEP','COST','MSFT','FANG','BKNG','AAPL']
list_of_symbols = ['PEP']

profile={"window":252,'interval':'1day','period':5*252}
stats={}

# end is not counted in
end = date.today()
delta=timedelta(days=profile['period'])
start=end-delta

for symbol in list_of_symbols:

    price_data=alpha_vantage_api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV',output_format='pandas', indexing_type='date'),symbol=symbol,start=start,end=end,interval=profile['interval'])
    price_data=alpha_vantage_output_standardized(price_data)
    print(price_data)

    # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
    # print(price_data)

    if price_data.empty:
        print('error downloading')
    else:
     backtest = ScoringSystem(min_rrr=1, backtest_window=profile['window'], balance=10000, commission=0, min_position=0.001)
     stats[symbol]=backtest.start(input_data=price_data)


# print(stats.loc["spearmanr"].mean())
# stats.to_csv('stats.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
