# from random import random,seed
# from time import time
# import numpy as np
# import pandas as pd
# from numpy import asarray,sum,zeros,all
# from numpy.linalg import norm
# from numpy.random import shuffle
# import matplotlib.pyplot as plt
# from matplotlib.pyplot import figure
# from kneed import KneeLocator
# from copy import deepcopy
#
# #the problem with fcm and any clustering algorithm is that a clear sigma must be defined for it
#
# # class self.datapoint:
# #     def __init__(self,self.data,cluster):
# #         self.self.data=self.data
# #         self.cluster=cluster
# #
# # fig = plt.figure()
# # ax = fig.add_subplot(111, projection='3d')
#
# # def plotter(color,ax,self.data,gradient=1.0):
# #     z=''
# #     h=''
# #     x=''
# #     y=''
# #
# #     if(len(self.data[0])==2):
# #      x = [self.data[i][0] for i in range(len(self.data))]
# #      y = [self.data[i][1] for i in range(len(self.data))]
# #     elif (len(self.data[0])>=3):
# #      x = [self.data[i][0] for i in range(len(self.data))]
# #      y = [self.data[i][1] for i in range(len(self.data))]
# #      z = [self.data[i][2] for i in range(len(self.data))]
# #
# #     if z=='':
# #         plt.plot(x, y, color, alpha=gradient)
# #         ax.view_init(azim=0, elev=90)
# #     elif h=='':
# #         print()
# #         #Axes3D.scatter(ax,x,y,z,gradient*color)
# #         ax.plot (x, y, z, color,alpha=gradient)
#
# # figure(figsize=(8, 6), dpi=80)
# # crisp=int(input("1 for crisp and 0 for not crisp "))
# # fig = plt.figure()
# # ax = fig.add_subplot(111, projection='3d')
# # plotter("bd",ax,self.data)
# # plt.show()
# # plt.close(fig)
# # colors={1:"bd",2:"gd",3:"md",4:"kd",5:"cd",6:"yd"}
#
# # tradeoff=0.3
# # def kneeFinder(self.data,tradeoff,mode=0):
# #     i=0
# #     finished=[0 for k in range(len(self.data))]
# #     if mode==0:
# #      for i in range(0,len(self.data)-1):
# #
# #          baseSlope=self.data[i+1]-self.data[i]
# #
# #          for j in range(i+1,len(self.data)-1):
# #              currentSlope=(self.data[j+1]-self.data[j])
# #              gap=tradeoff*abs(baseSlope)
# #
# #              if currentSlope-baseSlope>gap:
# #                  print()
# #                  break
# #              else:
# #                  baseSlope=currentSlope
# #                  finished[i]+=1
# #                  print()
# #      print()
# #      return np.argmax(np.array(finished))
# #     else:
# #         knee=None
# #         sensetivity=[1,2 ,3,4, 5,6, 10, 100, 200, 400]
# #         t = np.arange(0, len(self.data), 1)
# #         for i in range(len(self.data),-1,-1):
# #             kn = KneeLocator(t, np.array(self.data), curve='convex', direction='decreasing', S=sensetivity[i])
# #             knee = kn.knee
# #             if knee!=None:
# #                 break
# #         return knee
#
# #
# # def clusterIdentifier(Uik,self.data):
# #
# #     self.datapoints=[]
# #     for i in range(len(self.data)):
# #         self.datapoints.append(self.datapoint(self.data[i],0))
# #
# #     tempUik=np.transpose(Uik)
# #     print()
# #
# #     for j in range(len(tempUik)):
# #          print()
# #          index=np.argmax(tempUik[j])+1
# #          print()
# #          self.datapoints[j].cluster=index
# #     return self.datapoints
#
# # def clusterPlotter(ax,Uik,self.data,crisp):
# #     self.datapoints = clusterIdentifier(Uik, self.data)
# #
# #     if crisp:
# #      for i in range(len(self.datapoints)):
# #          print()
# #          plotter(colors[self.datapoints[i].cluster], ax, [[self.datapoints[i].self.data[k] for k in range(len(self.datapoints[i].self.data))]])
# #     else:
# #         for i in range(len(self.datapoints)):
# #             for j in range(len(Uik)):
# #                 print()
# #                 plotter(colors[j+1], ax ,[[self.datapoints[i].self.data[k] for k in range(len(self.datapoints[i].self.data))]],round(Uik[j][i],4))
# #                 print()
#
# def cost(data, centers, m, uik):
#     # tempArr = []
#     # for j in range(len(self.data)):
#     #     tempArr2=[]
#     #     for i in range(len(centers)):
#     #         tempArr2.append((Uik[i][j]**m)*(norm(self.data[j]-centers[i])**2))
#     #
#     #     tempArr2=sum(tempArr2)
#     #     tempArr.append(tempArr2)
#     # tempArr=sum(tempArr)
#     # return tempArr
#     value = 0
#     for i in range(len(data)):
#         for j in range(len(uik[i])):
#             value += (uik[i][j] ** m) * (norm(data[i] - centers[j])) ** 2
#     return value
#
# # def end_check_function():
# #     diffs = abs(asarray(prev_centers) - asarray(self.centers))
# #     diffs = [True if diff < self.epsilon else False for diff in diffs]
# #     pass
# #     convergence = True if sum(diffs) == len(diffs) else False
#
# class Fcm:
#  def __init__(self,data,c,m,epsilon,rand_selection=False):
#   self.perv_centers=None
#   self.centers=None
#   self.perv_u=None
#   self.u=None
#   self.data=data
#   self.c=c
#   self.m=m
#   self.epsilon=epsilon
#   #if the input data is sorted in a meaningful way, then rand selection may not be wise
#   self.rand_selection=rand_selection
#
#  def finish_check(self):
#      pass
#
#  def fuzzy_memberships_calculator(self):
#      Uik = zeros((len(self.centers), len(self.data)))
#      for i in range(len(self.centers)):
#          for k in range(len(self.data)):
#              constant = norm(self.data[k] - self.centers[i])
#              tempArr = []
#              if Uik[i][k] == 0:
#                  try:
#                      tempArr = asarray([norm(self.data[k] - self.centers[l]) for l in range(len(self.centers))])
#
#                      else:
#                       tempArr = 1/tempArr
#                       tempArr = tempArr*constant
#                       tempArr =tempArr**(2 / (self.m - 1))
#                       tempArr = sum(tempArr)
#                       Uik[i][k] = 1/tempArr
#
#      self.u=Uik
#
#  def center_updater(self):
#      tempArr=[]
#      for i in range(len(self.centers)):
#       tempArr2=[(self.u[i][k]**self.m)*self.data[k] for k in range(0,len(self.data))]
#       sum_values=asarray([0.0 for i in range(len(self.centers[0]))])
#       for j in range(len(tempArr2)):
#           sum_values+=tempArr2[j]
#       tempArr2=sum_values
#       tempArr3=[self.u[i][k]**self.m for k in range(0,len(self.data))]
#       tempArr3=sum(tempArr3)
#       tempArr.append(tempArr2/tempArr3)
#      self.centers=tempArr
#
#  def soft_predict(self):
#      if self.rand_selection:self.data=shuffle(self.data)
#      self.centers = [self.data[i] for i in range(1,self.data.shape[0],self.data.shape[0]//self.c)]
#      self.centers=self.centers[len(self.centers)-self.c:len(self.centers)]
#      pass
#      # while self.finish_check():
#      for i in range(0,100):
#       self.fuzzy_memberships_calculator()
#       pass
#       self.perv_centers=deepcopy(self.centers)
#       pass
#       self.perv_u=deepcopy(self.u)
#       pass
#       self.center_updater()
#       pass
#      pass
#     # colors={1:"b",2:"g",3:"m",4:"k",5:"y"}
#     # colors={1:5.0,2:10.0,3:15.0,4:20.0,5:25.0}
#     # colors = {1: "bd", 2: "gd", 3: "md", 4: "kd", 5: "cd",
#     #           6: "yd"}
#     # fig = plt.figure()
#     # ax = fig.add_subplot(111, projection='3d')
#     # plotter("bd",ax,self.data)
#     # plt.show()
#     # plt.close(fig)
#     # self.dataPoints=cluster_identifier(Uik,self.data)
#      # fig = plt.figure()
#      # ax = fig.add_subplot(111, projection='3d')
#      # for i in range(len(self.dataPoints)):
#      #    print()
#      #    plotter(colors[self.dataPoints[i].cluster],ax,[[self.dataPoints[i].self.data[k] for k in range(len(self.dataPoints[i].self.data))]])
#      # print()
#      # print("centers are")
#      # print(centers)
#      # plotter("yd",ax,centers)
#      # plt.show()
#      # plt.close(fig)
#
# # class Sar_fcm(Fcm):
# #     def __init__(self,data,c,m,epsilon,rand_selection=False):
# #         super(Sar_fcm,self).__init__(data,c,m,epsilon,rand_selection)
# #
# #     def finish_check(self):
# #         diff=abs(self.centers-self.perv_centers)
# #         diff=sum([])
#
#
#
#
#
#
#
# df=pd.read_csv("data1.csv").to_numpy()
# pass
# fcm=Fcm(data=df,c=3,m=2,epsilon=0.0001)
# fcm.soft_predict()
# pass
# cost=cost(data=fcm.data,centers=fcm.centers,m=fcm.m,uik=fcm.u)
# pass
#
#
#