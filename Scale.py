from numpy import nan
def scale(value, old_min, old_max):
    return nan if old_max==old_min else (value - old_min) / (old_max - old_min)
