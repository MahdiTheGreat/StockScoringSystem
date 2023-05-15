from main import simulator
from datetime import date
# this is used to simulate date input
#the end date is not counted
stats=simulator(list_of_symbols=['PEP'],profile={"short-term": {"window":390,'interval':'1min','period':7}},
                end_date=date(2023, 5, 8))
print(stats)

