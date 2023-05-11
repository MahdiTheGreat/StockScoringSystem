
from pandas import DataFrame
from yfinance import download
from re import compile,IGNORECASE,match

def slice_maker(delta):
    if hasattr(delta,'days'):
     years = delta.days // 365
     months =1+(delta.days - years * 365) // 30
     years+=1
     return "year{}month{}".format(years, months)
    else:
        return None


def column_finder(regex,df,flag=IGNORECASE):
    temp=list(filter(lambda x:match(regex,x,flag),df.columns))
    if len(temp)==1:return temp[0]
    return temp

def data_api_handler(ts,symbol,start_date,end_date,current_date,interval):
    #we must take into account if close prices are adjusted or not.
    delta = current_date-start_date
    data, meta_data=None,None
    match interval:
     case "1min"|"5min"|"15min"|"30min"|"60min":
         if (hasattr(delta,'days') and delta.days<30) or not hasattr(delta,'days'):
          data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='full')
          if data is None: return data
          csv_list = list(data)
          data = DataFrame.from_records(csv_list[1:], columns=csv_list[0])
          data.set_index(column_finder("time*",data),inplace=True)
          data.sort_index(inplace=True)
          for column in data.columns:
              data[column] = data[column].astype(float)
         else:
          data = download(symbol, start=start_date, end=end_date, interval=interval[0:len(interval)-2])

     case "1day":
         data = download(symbol, start=start_date, end=end_date, interval='1d')
    if data.empty: return None
    data.drop(columns=list(set(data.columns)-set(column_finder(regex="open|high|low|close",df=data))),inplace=True)
    data.rename(columns={"open": "Open", "high": "High", "low": "Low", 'close': 'Close'},inplace=True,errors='ignore')
    return (data[(data.index >= str(start_date)) & (data.index < str(end_date))])

