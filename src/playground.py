from main import simulator
from datetime import datetime,date,timedelta
# this is used to simulate date input
#the end date is not counted

# profiles={"short-term": {"window":390,'interval':'1min','period':7},
#           "medium-term": {"window":410,'interval':'60min','period':365},
#           "long-term": {"window":252,'interval':'1day','period':5*365}}
# period is always in days because that's how most api's are configured due to making caching easier
# list_of_symbols = ['QQQM','PEP','COST','MSFT','FANG','BKNG','AAPL']

# start_date = datetime.strptime('2021-01-05', '%Y-%m-%d').date()
# end_date = datetime.strptime('2021-01-06', '%Y-%m-%d').date()
# delta = end_date - start_date
# if delta<=timedelta(days=0):
#     print('error')

stats=simulator(list_of_symbols=['PEP',],profile={"long-term": {"window":21,'interval':'1day','period':100}},
                end_date=date(2023, 5, 8),precision=4,save_plot=True)
print(stats)




