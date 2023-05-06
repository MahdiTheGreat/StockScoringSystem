
from datetime import date

def slice_maker(start):
    end=date.today()
    delta=end-start
    year=delta.year if hasattr(delta,'year') else 1
    month=delta.month if hasattr(delta,'month') else 1
    return "year{}month{}".format(year,month)

def alpha_vantage_api_handler(ts,symbol,start,end,interval):
    #first interval must be specified and then the time period must be specefied becasue if interval is minutes for example,
    #then minutes must also be included when specfecying time slice but if interval is days, then only days must be considered
    #we must take into account if close prices are adjusted or not.
    pass
    delta=end-start
    data, meta_data=None,None
    match interval:
     case "1min"|"5min"|"15min"| "30min"|" 60min":
         if hasattr(delta,'month') and delta.month<1:
          data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='full')
         else:
          data, meta_data=ts.get_intraday_extended(symbol=symbol, interval=interval, slice=slice_maker(start))
     case "1day":
         data, meta_data = ts.get_daily_adjusted(symbol=symbol, outputsize='full')
         pass
    return data[(data.index >= str(start)) & (data.index <= str(end))]

def alpha_vantage_output_standardized(data):
    data=data.drop(columns=['5. adjusted close','6. volume', '7. dividend amount','8. split coefficient'])
    return data.rename(columns={"1. open": "Open", "2. high": "High", "3. low": "Low",'4. close':'Close'})

def yahoo_finance_output_standardized(data):
    data=data.drop(columns=['Close','Volume'])
    return data.rename(columns={'Adj Close':'Close'})