
# from yfinance import download
# from sklearn.cluster import KMeans
import numpy as np
from kneed import KneeLocator
from matplotlib import pyplot as plt
import pandas as pd
from mplfinance import plot
from skfuzzy.membership import gaussmf
from ta.wrapper import SMAIndicator as movingAverage
import swifter
import warnings
from fcmeans import FCM
warnings.filterwarnings('ignore', 'No knee/elbow found', )

def cumulative_gaussian_membership(x,mean,std,right_sided):
    if (x < mean and right_sided) or (x > mean and not right_sided): return gaussmf(x,mean,std)/2
    elif (x>3/2*mean and right_sided) or (x<3/2*mean and not right_sided):return 1
    else: return 0.5+gaussmf(x,3/2*mean,std)/2

def cross_membership(x,mean,std,res):
    temp=cumulative_gaussian_membership(x,mean,std,res)-gaussmf(x,mean,std)
    if res:
        return temp
    else: return -temp

def find_nearest(array, value):
    array = np.asarray(array)
    idx = (np.abs(array - value)).argmin()
    return array[idx]

def sse(labels,X):
    return np.sum((labels - X ) ** 2).tolist()

def mean_std_atr(pricedata,window):
    # High_Low = abs(1-pricedata['High']/pricedata['Low'])
    # High_cp = abs(1-pricedata['High']/pricedata['Close'])
    # Low_cp = abs(1-pricedata['Close']/pricedata['Low'])
    High_Low = (pricedata['High']-pricedata['Low'])/pricedata['Low']
    cp=pricedata['Close'].shift(-1)
    High_cp = (pricedata['High']-cp)/cp
    Low_cp = (pricedata['Low']-cp)/cp
    df = pd.concat([High_Low, High_cp, Low_cp], axis=1)
    true_range = pd.Series(np.max(df, axis=1).tolist())
    if window==-1:return np.mean(true_range),np.std(true_range)
    else:return movingAverage(close=true_range,window=window).sma_indicator().dropna().tolist(),true_range.rolling(window).std().dropna().tolist()

def plot_stock_data(pricedata,sars):
    print()
    plot(pricedata,type='candle',hlines=sars)
    plt.show()

def cost(data,centers,m,Uik):
    cost=0
    for i in range(len(data)):
        for j in range(len(Uik[i])):
            cost+=np.power(Uik[i][j],m)*np.power(np.linalg.norm(data[i]-centers[j]),2)
    return cost

def sar_finder(price_feature):
    centroids=None
    score=[]
    price_feature=np.asarray(price_feature).reshape(-1, 1)
    k=0
    knee= None
    while knee == None:
         k += 1
         fcm = FCM(n_clusters=k, m=2)
         fcm.fit(price_feature)
         labels = fcm.soft_predict(price_feature)
         fcm_cost=cost(price_feature,fcm.centers,2,labels)
         score.append(fcm_cost)
         if len(score)>2:
             knee = KneeLocator([i+1 for i in range(len(score))], score, S=1.0, curve="convex", direction="decreasing").knee
             if knee == None:
                 centroids=fcm.centers
    return centroids.flatten().tolist(),labels

def peak_valley_finder(pricedata):
    # priceDataFrame= pd.DataFrame(pricedata, columns=['data'])
    # print()
    peak =  pricedata[(pricedata.shift(1) > pricedata) & (pricedata.shift(-1) > pricedata)].tolist()
    valley = pricedata[(pricedata.shift(1) < pricedata) & (pricedata.shift(-1) < pricedata)].tolist()
    return peak+valley

# def strength_finder(peaks_valleys,sars,mean,std):
#     strengths={sars[i]:0 for i in range(len(sars))}
#     for peak_valley in peaks_valleys:
#      nearest_sar=find_nearest(sars,peak_valley)
#      ratio = (peak_valley - nearest_sar) / nearest_sar
#      strengths[nearest_sar]+=peak_valley*gaussmf(ratio,mean,std)
#     return strengths

def crossed_sars_detector(sars,open,close):
    crossed_sars=[]
    for sar in sars:
        if (open<sar and sar<close) or (close<sar and sar<open):crossed_sars.append(sar)
    return crossed_sars

def get_change(current, previous):
    if current == previous:
        return 100.0
    try:
        return (current - previous) / previous
    except ZeroDivisionError:
        return 0

def indicator_value(pricedata,mean,std):
    price_features = pricedata.loc[:, ["High", "Low"]]
    sars,probs= sar_finder(price_feature=pricedata.loc[:, 'High'].tolist() + pricedata.loc[:, 'Low'].tolist())
    plot_stock_data(pricedata=pricedata, sars=sars)
    peaks_valleys=[]
    uptrend = True if pricedata.iloc[-1]['Close'] > pricedata.iloc[-1]['Open'] else False
    for col in price_features.columns:
        peaks_valleys+=peak_valley_finder(pricedata=price_features[col])
    strengths=np.sum(probs,axis=0)
    print()
    nearest_sar_close=find_nearest([*strengths],pricedata.iloc[-1]['Close'])
    nearest_sar_open=find_nearest([*strengths],pricedata.iloc[-1]['Open'])
    value=0
    crossed_sars=crossed_sars_detector(sars,close=pricedata.iloc[-1]['Close'],open=pricedata.iloc[-1]['Open'])
    if len(crossed_sars)>0:
        for sar in crossed_sars:
            value+=cross_membership(get_change(pricedata.iloc[-1]['Close'],sar),mean,std,uptrend)
    if nearest_sar_close not in crossed_sars:
        value += cross_membership(get_change(pricedata.iloc[-1]['Close'],nearest_sar_close), mean, std, uptrend)
    if nearest_sar_open not in crossed_sars:
        value += cross_membership(get_change(pricedata.iloc[-1]['Open'], nearest_sar_open), mean, std,not uptrend)
    return value


# pricedata = download('AMZN', '2012-5-1', '2013-1-1')
# pricedata.to_csv('pricedata.csv')
pricedata=pd.read_csv('pricedata.csv',parse_dates=True,index_col=0)
window=60
mean,std=mean_std_atr(pricedata=pricedata,window=window)
pricedata=pricedata.iloc[window-1:len(pricedata)]
pricedata.insert(0,"mean",mean)
pricedata.insert(0,"std",std)
indicatorValues=[]
# plot_stock_data(pricedata,[])
momentum=roc(pricedata.loc[:,'Close'],window=window).roc().dropna().tolist()
#plt.plot(momentum)
# plt.show()
def value_adder(temp):
    window_priceData=pricedata.loc[temp.index]
    mean,std=window_priceData.iloc[-1]["mean"],window_priceData.iloc[-1]["std"]
    indicatorValues.append(indicator_value(pricedata=window_priceData,mean=mean,std=std))
    return 1
#pricedata.swifter.rolling(window).apply(value_adder,raw=False)
pricedata['Close'].rolling(window=window).apply(value_adder,raw=False)
plt.plot([i for i in range(len(indicatorValues))],indicatorValues)
plt.show()
indicatorValues=indicatorValues[1:len(indicatorValues)]
# print(pearsonr(indicatorValues,momentum))
# print(spearmanr(rankdata(indicatorValues).tolist(),rankdata(momentum).tolist()))