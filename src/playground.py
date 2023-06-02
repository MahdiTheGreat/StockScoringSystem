from main import simulator
from datetime import date
# this is used to simulate date input
#the end date is not counted
stats=simulator(list_of_symbols=['PEP'],profile={"long-term": {"window":21,'interval':'1day','period':5*365}},
                end_date=date(2023, 5, 8),percision=4)
print(stats)




