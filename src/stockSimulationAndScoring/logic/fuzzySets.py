import numpy as np
import matplotlib.pyplot as plt
from skfuzzy.membership import gaussmf,trapmf
import arabic_reshaper
from bidi.algorithm import get_display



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
# y1label = get_display( arabic_reshaper.reshape("عبور نکرده(D)"))
# y2label = get_display( arabic_reshaper.reshape('عبور به سمت بالا(A)'))
# y3label = get_display( arabic_reshaper.reshape('عبور به سمت پایین(D)'))
# xlabel=get_display( arabic_reshaper.reshape('"تفاوت قیمت(٪)"'))
y1label = get_display( arabic_reshaper.reshape("عبور نکرده(D)"))
y2label = get_display( arabic_reshaper.reshape('عبور به سمت بالا(A)'))
y3label = get_display( arabic_reshaper.reshape('بور به سمت پایین(B)'))
xlabel=get_display( arabic_reshaper.reshape('"تفاوت قیمت(٪)"'))
plt.plot(x,y1,color='blue',label=y1label)
plt.plot(x,y2,color='red',label=y2label)
plt.plot(x,y3,color='green',label=y3label)
plt.xlabel(xlabel)
plt.legend()
plt.show()



# x=np.arange(0,200,1)
# y1=skfuzzy.membership.trapmf(x,[0,0,110,130])
# y2=skfuzzy.membership.trapmf(x,[115,140,155,180])
# # y2=skfuzzy.membership.trimf(x,[155,160,165])
# y3=skfuzzy.membership.trapmf(x,[180,185,200,200])
# y1label = get_display( arabic_reshaper.reshape("قد کوتاه"))
# y2label = get_display( arabic_reshaper.reshape('قد متوسط'))
# y3label = get_display( arabic_reshaper.reshape('قد بلند'))
# xlabel=get_display( arabic_reshaper.reshape('"قد(cm)"'))
# plt.plot(x,y1,color='blue',label=y1label)
# plt.plot(x,y2,color='red',label=y2label)
# plt.plot(x,y3,color='green',label=y3label)
# plt.xlabel(xlabel)
# plt.legend()
# plt.show()
