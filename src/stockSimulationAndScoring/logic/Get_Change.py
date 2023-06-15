
from numpy import nan
def get_change(current, previous):
    if current == previous:
        return 100.0
    try:
        return 0 if (current - previous) / previous==nan else (current - previous) / previous
    except ZeroDivisionError:
        return 0