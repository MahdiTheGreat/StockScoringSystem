from pandas import DataFrame,notnull
from stockSimulationAndScoring.logic.Backtest import ScoringSystemBacktest,ScoringSystem
from datetime import timedelta, datetime
from pytz import timezone
from alpha_vantage.timeseries import TimeSeries
from mplfinance import plot
from numpy import nan
# the two lines of code below are for using matplotlib on a separate thread from the main thread
# as matplotlib is not thread safe
import matplotlib
matplotlib.use('Agg')
from stockSimulationAndScoring.logic.data_adaptor import data_api_handler
import os
from djangoConfigs.settings import BASE_DIR

import os, shutil

def folder_emptier(folder_path):
 for filename in os.listdir(folder_path):
     file_path = os.path.join(folder_path, filename)
     try:
         if os.path.isfile(file_path) or os.path.islink(file_path):
             os.unlink(file_path)
         elif os.path.isdir(file_path):
             shutil.rmtree(file_path)
     except Exception as e:
         print('Failed to delete %s. Reason: %s' % (file_path, e))

def comment_maker(value, size, tp, sl):
    if value==0: return None
    comment = "recommend to "
    if value > 0:
        comment += 'long'
    elif value<0:
        comment += 'short'
    comment += ' with ' + str(size*100) + " percent of capital with tp of " + str(tp) + ' and sl of ' + str(sl)
    return comment

def runner(list_of_symbols, profile, end_date, precision,simulation=True,return_csv=True,save_plot=False):
    image_path=os.path.join(BASE_DIR,'stockSimulationAndScoring/static/img/')
    folder_emptier(image_path)
    profile_name = list(profile.keys())[0]
    profile = profile[profile_name]
    delta = timedelta(days=profile['period'])
    # time delta only has days because days is more standard
    # as opposed to months,where it's sometimes 30 days and sometimes 31 days
    start_date = end_date - delta
    # this is a rather rudimentary way of doing this as we can probably specify timezone in page meta
    current_date = datetime.now(timezone('America/New_York')).date()
    # here stats is an array because return data is uneven
    stats =[]
    for symbol in list_of_symbols:
     price_data=None
     temp_dict = {'symbol': symbol}
     try:
      price_data = data_api_handler(ts=TimeSeries(key='70BTWZK7RRRG03VV', output_format='csv')
                                    ,symbol=symbol, start_date=start_date,
                                    end_date=end_date, current_date=current_date,
                                    interval=profile['interval'])
     except Exception as e:
         temp_dict = {**temp_dict, **{'error':e.args[0]}}
     if price_data is None:
         stats.append(temp_dict)
         continue
     else:
         if simulation:
          simulation_data = price_data[0:price_data.shape[0]-1]
          backtest = ScoringSystemBacktest( min_rrr=1, backtest_window=profile['window'], balance=10000,
                                           commission=0,
                                           precision=precision)
          temp_stats=backtest.start(input_data=simulation_data)
          if isinstance(temp_stats,dict):
              temp_dict = {**temp_dict, **temp_stats}

         window_of_data = price_data.iloc[price_data.shape[0] - profile['window']:price_data.shape[0]]
         temp_arr=list(ScoringSystem(precision=precision).run(window_of_data))
         temp_arr=[round(x,precision) for x in temp_arr]
         value, size, nb, na=list(temp_arr)
         temp_dict['value'] = value
         tp = na if value > 0 else nb
         sl= list({na, nb}-{tp})[0]
         temp_dict['comment']=comment_maker(value=value, size=size,tp=tp,sl=sl)
         if save_plot:
          hlines=[] if value==0 else [tp, sl]
          plot(window_of_data, hlines=dict(hlines=hlines, colors=('g', 'r'), linestyle='-.'),
               type='candle',closefig=True, style='charles',savefig=
                       image_path+symbol + '.png')

     stats.append(temp_dict)

    stats = DataFrame(stats)
    un_averagable_columns=['symbol', 'comment','error']
    un_averagable_columns = [column for column in un_averagable_columns if column in stats.columns]

    stats = stats[[*un_averagable_columns,*list({*stats.columns}-
                         {*un_averagable_columns})]]
    mean_row=stats.iloc[:,len(un_averagable_columns):stats.shape[1]].mean(axis=0,skipna=True).round(decimals=precision)

    if return_csv:
     nan_row = [nan for i in range(len(un_averagable_columns))]
     stats.loc[len(stats.index)] = [*nan_row, *list(mean_row)]
     stats.to_csv(profile_name + '.csv')
     return stats

    else:
        mean_row_dict=mean_row.to_dict()
        mean_row_dict={'mean '+k:mean_row_dict[k] for k in mean_row_dict.keys()}
        stat_dicts_list=stats.to_dict(orient='records')
        stat_dicts_list.append(mean_row_dict)
        # the below answer is because the returned stats could have uneven rows
        return [{k:v for k,v in m.items() if notnull(v)} for m in stat_dicts_list]
