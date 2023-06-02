import numpy as np
import matplotlib.pyplot as plt
from skfuzzy.membership import gaussmf


def halfGaussianMemebership(x,mean,sigma,right_sided):
   if (x>=mean and right_sided) or (x<=mean and not right_sided):return 1
   else: return gaussmf(x,mean,sigma)

x=np.arange(-2,2,0.01)
y1=gaussmf(x,0,0.5)
y2=[]
for value in x:
 y2.append(halfGaussianMemebership(value,0+1.5,0.5,True))
y3=[]
for value in x:
 y3.append(halfGaussianMemebership(value,0-1.5,0.5,False))
plt.plot(x,y1,color='blue',label="not crossed")
plt.plot(x,y2,color='red',label="crossed above")
plt.plot(x,y3,color='green',label="crossed below")
plt.xlabel("% price difference")
plt.legend()
plt.show()

