from pandas import DataFrame
from ScoringSystem import ScoringSystem
from datetime import date,timedelta
from alpha_vantage.timeseries import TimeSeries

def slice_maker(start):
    end=date.today()
    delta=end-start
    year=1 if delta.year<1 else delta.year
    month=1 if delta.month<1 else delta.month
    return "year{}month{}".format(year,month)

def api_handler(ts,symbol,start,end,interval):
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

# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':252},
#           "long-term": {"window":252,'interval':'1day','period':5*252}}

# list_of_symbols = ['^IXIC','PEP','COST','MSFT','FANG','BKNG','AAPL']
list_of_symbols = ['PEP']

profile={"window":252,'interval':'1day','period':5*252}
stats={}

# end is not counted in
end = date.today()
delta=timedelta(days=7)
start=end-delta

for symbol in list_of_symbols:
    price_data=api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV',output_format='pandas', indexing_type='date'),symbol=symbol,start=start,end=end,interval=profile['interval'])
    pass
    if price_data.empty:
        print('error downloading')
    else:
     pass
     backtest = ScoringSystem(min_rrr=1, backtest_window=profile['window'], balance=10000, commission=0, min_position=0.001)
     stats[symbol]=backtest.start(input_data=price_data)


# print(stats.loc["spearmanr"].mean())
# stats.to_csv('stats.csv')
# data = read_csv('price_data.csv', parse_dates=True, index_col=0)
