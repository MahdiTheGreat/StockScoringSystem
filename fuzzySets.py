import numpy as np
import matplotlib.pyplot as plt
from skfuzzy.membership import gaussmf
import arabic_reshaper
from bidi.algorithm import get_display

def halfGaussianMemebership(x,mean,sigma,right_sided):
   if (x>=mean and right_sided) or (x<=mean and not right_sided):return 1
   else: return gaussmf(x,mean,sigma)

x=np.arange(-2,2,0.01)
title=get_display( arabic_reshaper.reshape('مجموعه های فازی'))
y1=gaussmf(x,0,0.5)
y2=[]
for value in x:
 y2.append(halfGaussianMemebership(value,0+1.5,0.5,True))
y3=[]
for value in x:
 y3.append(halfGaussianMemebership(value,0-1.5,0.5,False))
y1label = get_display( arabic_reshaper.reshape("عبور نکرده"))
y2label = get_display( arabic_reshaper.reshape('عبور به سمت بالا'))
y3label = get_display( arabic_reshaper.reshape('عبور به سمت پایین'))
xlabel=get_display( arabic_reshaper.reshape('"تفاوت قیمت(%)"'))
plt.plot(x,y1,color='blue',label=y1label)
plt.plot(x,y2,color='red',label=y2label)
plt.plot(x,y3,color='green',label=y3label)
plt.xlabel(xlabel)
plt.legend()
plt.show()
