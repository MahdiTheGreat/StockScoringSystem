import numpy as np
import pandas as pd

test=[1,2,3,4,5,6,7,8]
weights=[i for i in range(1,len(test)+1)]
print(np.ma.average(np.asarray(test), axis=None, weights=np.asarray(weights)))
