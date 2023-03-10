import fuzzylite as fl
import numpy as np
import matplotlib.pyplot as plt

x=np.arange(-2,2,0.01)
std=0.5
sensitivity=3
sell=fl.Sigmoid('sell',slope=0)
hold=fl.Gaussian("hold",mean=0,standard_deviation=std)
buy=fl.Sigmoid('buy',slope=0)
y1=[]
y2=[]
y3=[]
for value in x:
 y1.append(sell.membership(value))
 y2.append(hold.membership(value))
 y3.append(buy.membership(value))
plt.plot(x,y1,color='blue',label="not crossed")
plt.plot(x,y2,color='red',label="hold")
plt.plot(x,y3,color='green',label="crossed below")
plt.xlabel("% price difference")
plt.legend()
plt.show()
x=np.arange(-2,2,0.01)