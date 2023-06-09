from pandas import DataFrame,to_numeric
from Backtest import ScoringSystemBacktest
from datetime import timedelta, datetime
from pytz import timezone
from alpha_vantage.timeseries import TimeSeries
from data_adaptor import data_api_handler
from mplfinance import plot
from data_adaptor import column_row_finder



def simulator(list_of_symbols, profile, end_date, precision,return_csv=True,save_plot=False,comment=False):
    profile_name = list(profile.keys())[0]
    profile = profile[profile_name]
    delta = timedelta(days=profile['period'])
    # time delta only has days because days is more standard
    # as opposed to months,where it's sometimes 30 days and sometimes 31 days
    start_date = end_date - delta
    current_date = datetime.now(timezone('America/New_York')).date()
    stats ={}
    for symbol in list_of_symbols:
        price_data = data_api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV', output_format='csv')
                                      , symbol=symbol, start_date=start_date,
                                      end_date=end_date, current_date=current_date,
                                      interval=profile['interval'])
        # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
        if price_data is None:
            print("error downloading")
            return price_data
        else:
            # price_data = yahoo_finance_output_standardized(download(symbol, start=start, end=end, interval=profile['interval']))
            backtest = ScoringSystemBacktest( min_rrr=1, backtest_window=profile['window'], balance=10000,
                                             commission=0,
                                             precision=precision)
            temp_stats= backtest.start(input_data=price_data,comment=comment)
            window_of_data = price_data.iloc[price_data.shape[0] - profile['window']:price_data.shape[0]]
            if save_plot:
             plot(window_of_data, hlines=dict(hlines=[temp_stats['na'], temp_stats['nb']], colors='g', linestyle='-.'),
                  type='candle', style='charles', savefig='django_src/stockSimulationAndScoring/static/img/' +
                                                          symbol + '.png')
            stats[symbol] =temp_stats

    stats = DataFrame(stats)
    if comment==False:stats["averages"] = stats.mean(axis=1)
    stats = stats.round(decimals=precision)
    if return_csv:
     stats.to_csv(profile_name + '.csv')
     return stats
    else:return stats.to_dict()
