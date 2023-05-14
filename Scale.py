from numpy import nan
def scale(value, old_min, old_max):
    if old_max == old_min: return nan
    elif value<old_min or value>old_max: raise Exception("value is not supported")
    temp=(value - old_min) / (old_max - old_min)
    if temp==nan:
        if value-old_min<old_max-value:
            return 0
        else:return 1
    else:return temp
