from numpy import nan
class Value_not_in_range(Exception):
    def __init__(self,below_range):
        super(Value_not_in_range, self).__init__("value is not in range")
        self.below_range=below_range


def scale(value, old_min, old_max):
    if old_max == old_min: return nan
    elif value<old_min:
        raise Value_not_in_range(below_range=True)
    elif value>old_max:
        raise Value_not_in_range(below_range=False)
    temp=(value - old_min) / (old_max - old_min)
    if temp==nan:
        if value-old_min<old_max-value:
            return 0
        else:return 1
    else:return temp
