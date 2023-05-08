
from datetime import date
from pandas import DataFrame
import numpy as np

def slice_maker(start):
    end=date.today()
    delta=end-start
    if hasattr(delta,'days'):
     years = delta.days // 365
     months = (delta.days - years * 365) // 30
     days = (delta.days - years * 365 - months * 30)
     months=months+1 if days>0 else months
     if months==13 or months==0:
         if months==13:years+=1
         months=1
     if years>2:return None
     elif years==0:years=1
     return "year{}month{}".format(years, months)
    else: return None

def alpha_vantage_api_handler(ts,symbol,start,end,interval):
    #first interval must be specified and then the time period must be specefied becasue if interval is minutes for example,
    #then minutes must also be included when specfecying time slice but if interval is days, then only days must be considered
    #we must take into account if close prices are adjusted or not.
    delta=end-start
    data, meta_data=None,None

    match interval:
     case "1min"|"5min"|"15min"|"30min"|"60min":

         if (hasattr(delta,'days') and delta.days<30) or not hasattr(delta,'days'):
          data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='full')

         else:
          slice=slice_maker(start)
          data, meta_data=ts.get_intraday_extended(symbol=symbol, interval=interval, slice=slice)

     case "1day":
         data, meta_data = ts.get_daily_adjusted(symbol=symbol, outputsize='full')

    if data is None:return data
    csv_list = list(data)
    data = DataFrame.from_records(csv_list[1:], columns=csv_list[0]).set_index('timestamp').sort_index()
    return data[(data.index >= str(start)) & (data.index <= str(end))]

def alpha_vantage_output_standardized(data):
    print()
    data=data.drop(columns=['adjusted close','volume', 'dividend amount','split coefficient'],errors='ignore')
    for column in data.columns:
        data[column] = data[column].astype(float)
    return data.rename(columns={"open": "Open", "high": "High", "low": "Low",'close':'Close'})

def yahoo_finance_output_standardized(data):
    data=data.drop(columns=['Close','Volume'],errors='ignore')
    return None if data.empty else data.rename(columns={'Adj Close':'Close'})