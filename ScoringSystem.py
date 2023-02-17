# from yfinance import download
# from sklearn.cluster import KMeans
import numpy as np
from kneed import KneeLocator
from matplotlib import pyplot as plt
import pandas as pd
from mplfinance import plot,make_addplot
from skfuzzy.membership import gaussmf
from ta.wrapper import SMAIndicator as movingAverage
import swifter
import warnings
from fcmeans import FCM
from yfinance import download

warnings.filterwarnings('ignore', 'No knee/elbow found', )


def find_nearest(array, value):
    if not array:return None
    array = np.asarray(array)
    idx = (np.abs(array - value)).argmin()
    return array[idx]


def sse(labels, X):
    return np.sum((labels - X) ** 2).tolist()


def half_gaussian_membership(x, mean, sigma, right_sided):
    if (x >= mean and right_sided) or (x <= mean and not right_sided):
        return 1
    else:
        return gaussmf(x, mean, sigma)


def mean_std_atr(pricedata):
    high_low = (pricedata['High'] - pricedata['Low']) / pricedata['Low']
    cp = pricedata['Close'].shift(-1)
    high_cp = (pricedata['High'] - cp) / cp
    low_cp = (pricedata['Low'] - cp) / cp
    df = pd.concat([high_low, high_cp, low_cp], axis=1)
    true_range = pd.Series(np.max(df, axis=1).tolist())
    return np.mean(true_range), np.std(true_range)


def plot_stock_data(pricedata, sars):
    plot(pricedata, type='candle', hlines=sars)
    plt.show()


def cost(data, centers, m, uik):
    cost = 0
    for i in range(len(data)):
        for j in range(len(uik[i])):
            cost += np.power(uik[i][j], m) * np.power(np.linalg.norm(data[i] - centers[j]), 2)
    return cost


def sar_finder(price_feature):
    centroids = None
    score = []
    print()
    price_feature = np.asarray(price_feature).reshape(-1, 1)
    k = 0
    m = 2
    knee = None
    while knee is None:
        k += 1
        fcm = FCM(n_clusters=k, m=m)
        fcm.fit(price_feature)
        labels = fcm.soft_predict(price_feature)
        fcm_cost = cost(price_feature, fcm.centers, m, labels)
        score.append(fcm_cost)
        if len(score) > 2:
            knee = KneeLocator([i + 1 for i in range(len(score))], score, S=1.0, curve="convex",
                               direction="decreasing").knee
            if knee is None:
                centroids = fcm.centers
    return centroids.flatten().tolist(), labels


def crossed_sars_detector(sars, open, close):
    crossed_sars = []
    for sar in sars:
        if (open < sar and sar < close) or (close < sar and sar < open): crossed_sars.append(sar)
    return crossed_sars


def get_change(current, previous):
    if current == previous:
        return 100.0
    try:
        return (current - previous) / previous
    except ZeroDivisionError:
        return 0


def indicator_value(pricedata):
    mean, std = mean_std_atr(pricedata=pricedata)
    sars, labels = sar_finder(price_feature=pricedata.loc[:, 'High'].tolist() + pricedata.loc[:, 'Low'].tolist())
    uptrend = True if pricedata.iloc[-1]['Close'] > pricedata.iloc[-1]['Open'] else False
    strengths = dict(zip(sars, np.sum(labels, axis=0).tolist()))
    value = 0
    crossed_sars = crossed_sars_detector(sars, close=pricedata.iloc[-1]['Close'], open=pricedata.iloc[-1]['Open'])
    if crossed_sars:
        for sar in crossed_sars:
            temp=half_gaussian_membership(get_change(pricedata.iloc[-1]['Close'], sar),mean,std,uptrend)*strengths[sar]
            value+=temp
    else:
     if uptrend:
         candidates=list(filter(lambda sar: sar < pricedata.iloc[-1]['Open'], sars))
         if candidates:
          nearest_sar_open = find_nearest(candidates, pricedata.iloc[-1]['Open'])
          temp=gaussmf(get_change(pricedata.iloc[-1]['Close'], nearest_sar_open), 0, std)*strengths[nearest_sar_open]
          value += temp
     if not uptrend:
        candidates=list(filter(lambda sar: sar>pricedata.iloc[-1]['Close'], sars))
        if candidates:
         nearest_sar_close = find_nearest(candidates,pricedata.iloc[-1]['Close'])
         temp=gaussmf(get_change(pricedata.iloc[-1]['Close'], nearest_sar_close), 0, std)*strengths[nearest_sar_close]
         value +=temp


    plot_stock_data(pricedata=pricedata, sars=sars)
    if uptrend:
        return value
    else:
        return -value

def value_adder(temp):
    window_priceData = pricedata.loc[temp.index]
    indicatorValues.append(indicator_value(pricedata=window_priceData))
    return 1

pricedata = download('AMZN', '2022-5-11', '2022-7-10')
pricedata.to_csv('pricedata.csv')
pricedata = pd.read_csv('pricedata.csv', parse_dates=True, index_col=0)
window = 30
# print()
# pricedata = pricedata.iloc[window:len(pricedata)]
indicatorValues = []
temp=indicator_value(pricedata)

# pricedata.swifter.rolling(window).apply(value_adder,raw=False)
pricedata['Close'].rolling(window=window).apply(value_adder, raw=False)
plt.plot([i for i in range(len(indicatorValues))], indicatorValues)
plt.show()

