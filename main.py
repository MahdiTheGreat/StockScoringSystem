from pandas import DataFrame
from ScoringSystem import ScoringSystem
from datetime import date, timedelta, datetime
from pytz import timezone
from alpha_vantage.timeseries import TimeSeries
from data_adaptor import data_api_handler

# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':365},
#           "long-term": {"window":252,'interval':'1day','period':5*365}}
# period is always in days because that's how most api's are configured due to making caching easier
# list_of_symbols = ['QQQM','PEP','COST','MSFT','FANG','BKNG','AAPL']

def simulator(list_of_symbols,profile,end_date):
    profile_name=list(profile.keys())[0]
    profile=profile[profile_name]
    delta = timedelta(days=profile['period'])
    # time delta only has days because days is more standard
    # as opposed to months,where it's sometimes 30 days and sometimes 31 days
    start_date = end_date - delta
    current_date = datetime.now(timezone('America/New_York')).date()
    stats = {}
    for symbol in list_of_symbols:
        price_data = data_api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV', output_format='csv')
                                      , symbol=symbol, start_date=start_date,
                                      end_date=end_date, current_date=current_date,
                                      interval=profile['interval'])
        # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
        if price_data is None:
            print("error downloading")
        else:
            # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
            backtest = ScoringSystem(min_rrr=1, backtest_window=profile['window'], balance=10000, commission=0,
                                     precision=3)
            stats[symbol] = backtest.start(input_data=price_data)
    stats = DataFrame.from_dict(stats)
    stats["averages"] = stats.mean(axis=1, skipna=True)
    stats.to_csv(profile_name)
    return stats

# this is used to simulate date input
#the end date is not counted
stats=simulator(list_of_symbols=['PEP'],profile={"short-term": {"window":390,'interval':'1min','period':7}},
                end_date=date(2023, 5, 8))
print(stats)





