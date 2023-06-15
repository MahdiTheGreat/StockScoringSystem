
from pandas import DataFrame,to_numeric
from yfinance import download
# from yahoo_fin import stock_info as si
from re import IGNORECASE,match

def slice_maker(delta):
    if hasattr(delta,'days'):
     years = delta.days // 365
     months =1+(delta.days - years * 365) // 30
     years+=1
     return "year{}month{}".format(years, months)
    else:
        return None

# def get_rows(df):
#     temp=df.rows
#     pass
#     return df.loc[0, :].values.flatten().tolist()

def column_row_finder(regex,df,flag=IGNORECASE,negation=False):
    # column_row=df.columns if column else get_rows(df)
    # print()
    filtered_list=list(filter(lambda x:match(regex,x,flag),df.columns))
    if negation:filtered_list=list(set(df.columns)-set(filtered_list))
    if len(filtered_list)==1:return filtered_list[0]
    return filtered_list

def data_api_handler(ts,symbol,start_date,end_date,current_date,interval):

    #we must take into account if close prices are adjusted or not.
    delta = current_date-start_date
    data, meta_data=None,None
    match interval:
     case "1min"|"5min"|"15min"|"30min"|"60min":
         if (hasattr(delta,'days') and delta.days<30) or not hasattr(delta,'days'):
          data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='full')
          if data is None: raise Exception('no data found')
          data=DataFrame(data)
          data.columns=data.iloc[0]
          data=data.iloc[1:data.shape[0]:]
          data.index=data['timestamp']
          data.drop(['timestamp'], axis=1,inplace=True)
          for column in data.columns:
              data[column] = to_numeric(data[column])
         else:
          # data = si.get_data(interval=interval[0:len(interval)-2], start_date=start_date, end_date=end_date, ticker='1m')
          data = download(symbol, start=start_date, end=end_date, interval=interval[0:len(interval)-2])
     case "1day":
      data = download(symbol, start=start_date, end=end_date, interval='1d')

    if data.empty: raise Exception('no data found')
    data.drop(columns=list(set(data.columns)-set(column_row_finder(regex="open|high|low|close",df=data))),inplace=True)
    data.rename(columns={"open": "Open", "high": "High", "low": "Low", 'close': 'Close'},inplace=True,errors='ignore')
    return (data[(data.index >= str(start_date)) & (data.index < str(end_date))])

