import numpy as np
from kneed import KneeLocator
from matplotlib import pyplot as plt
import pandas as pd
from mplfinance import plot, make_addplot
from skfuzzy.membership import gaussmf
import warnings
from fcmeans import FCM
from yfinance import download
from sklearn import linear_model
from enum import Enum
from scipy.stats import spearmanr, rankdata


class Status(Enum):
    not_pending = 0
    semi_pending = 1
    pending = 2


warnings.filterwarnings('ignore', 'No knee/elbow found', )


def find_nearest(array, value):
    if not array: return None
    array = np.asarray(array)
    idx = (np.abs(array - value)).argmin()
    return array[idx]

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


def indicator_value(pricedata, sars, sar_strength_dict,bounce=False):
    mean, std = mean_std_atr(pricedata=pricedata)
    uptrend = True if pricedata.iloc[-1]['Close'] > pricedata.iloc[-1]['Open'] else False
    value = 0
    crossed_sars = crossed_sars_detector(sars, close=pricedata.iloc[-1]['Close'], open=pricedata.iloc[-1]['Open'])

    if crossed_sars:
        print()
        for sar in crossed_sars:
            temp = half_gaussian_membership(get_change(pricedata.iloc[-1]['Close'], sar), mean, std, uptrend) * \
                   sar_strength_dict[sar]
            value += temp
    elif bounce:
        if uptrend:
            candidates = list(filter(lambda sar: sar < pricedata.iloc[-1]['Open'], sars))
            if candidates:
                nearest_sar_open = find_nearest(candidates, pricedata.iloc[-1]['Open'])
                temp = gaussmf(get_change(pricedata.iloc[-1]['Close'], nearest_sar_open), 0, std) * sar_strength_dict[
                    nearest_sar_open]
                value += temp
        if not uptrend:
            candidates = list(filter(lambda sar: sar > pricedata.iloc[-1]['Close'], sars))
            if candidates:
                nearest_sar_close = find_nearest(candidates, pricedata.iloc[-1]['Close'])
                temp = gaussmf(get_change(pricedata.iloc[-1]['Close'], nearest_sar_close), 0, std) * sar_strength_dict[
                    nearest_sar_close]
                value += temp

    candidates = list(filter(lambda sar: sar < pricedata.iloc[-1]['Close'], sars))
    nearest_sar_below_close = find_nearest(candidates, pricedata.iloc[-1]['Close']) if candidates else \
    pricedata.iloc[-1]['Close'] * (1 - mean)
    candidates = list(filter(lambda sar: sar > pricedata.iloc[-1]['Close'], sars))
    nearest_sar_above_close = find_nearest(candidates, pricedata.iloc[-1]['Close']) if candidates else \
    pricedata.iloc[-1]['Close'] * (1 + mean)

    if uptrend:
        return value, nearest_sar_below_close, nearest_sar_above_close
    else:
        return -value, nearest_sar_below_close, nearest_sar_above_close


class Order:
    def __init__(self, size, price, sl, tp, long, limit=None, pending_status=Status.not_pending):
        self.size = size
        self.price = price
        self.sl = sl
        self.tp = tp
        self.limit = limit
        self.long = long
        self.pending_status = pending_status
        self.trailing_loss = None


class Backtest:
    def __init__(self,equity,commission,window=1,**kwargs):
        self.equity = equity
        self.commission=commission
        self.window=window
        self.equity_max = -np.inf
        self.equity_min = np.inf
        self.orders = []
        self.filled_orders = []
        self.pl_list = []
        self.kwargs_assigner(kwargs)

    def kwargs_assigner(**kwargs):
        for key, value in kwargs.items():
            locals()[key] = value

    def equity_adder(self, added_value):
        self.equity += added_value
        self.equity_max = max(self.equity_max, self.equity)
        self.equity_min = min(self.equity_min, self.equity)

    def get_equity(self):
        return self.equity

    def stats(self):
        stats = dict()
        profits = list(filter(lambda x: x > 0, self.pl_list))
        losses = list(filter(lambda x: x <= 0, self.pl_list))
        stats['max_drawback'] = self.equity_max - self.equity_min
        stats['avg_profit'] = np.nan
        stats['rate'] = np.nan
        stats['profit_factor'] = np.nan
        stats["equity"] = backtest.equity
        if profits:
            profit_sum = sum(profits)
            stats['avg_profit'] = profit_sum / len(self.pl_list)
            stats['rate'] = 1
            if losses:
                loss_sum = sum(losses)
                stats['profit_factor'] = profit_sum / loss_sum
                stats['rate'] = len(profits) / (len(profits) + len(losses))

        return stats

    def order_filler(self):
        for order in self.orders:
            order_equity = order.size * self.get_equity()
            price = self.current_period.iloc[0]['Open'] if order.pending_status else self.current_period.iloc[0][
                'Close']
            authorized_order_flag = False
            match order.pending_status:
                case Status.semi_pending:
                    order.pending_status = Status.pending
                    return 0
            if order.limit:
                if ((order.long and price <= order.limit) or (not order.long and price >= order.limit)):
                    authorized_order_flag = True
                else:
                    self.orders.remove(order)
            else:
                authorized_order_flag = True

            if authorized_order_flag:
                order.size = order_equity / price
                order.price = price
                order.trailing_loss = get_change(order.price, order.sl)
                self.equity_adder(-order_equity)
                self.orders.remove(order)
                self.filled_orders.append(order)

    def filled_order_manager(self):
        for order in self.filled_orders:
            executed_price = None
            if order.long:
                if order.sl >= self.current_period.iloc[0]['Low']:
                    executed_price = order.sl
                elif order.tp <= self.current_period.iloc[0]['High']:
                    executed_price = order.tp
            else:
                if order.sl <= self.current_period.iloc[0]['High']:
                    executed_price = order.sl
                elif order.tp >= self.current_period.iloc[0]['Low']:
                    executed_price = order.tp
            if executed_price:
                long_profit = order.size * executed_price - order.size * order.price
                if order.long:
                    self.equity_adder(order.size * executed_price)
                    self.pl_list.append(long_profit)
                else:
                    self.equity_adder(-long_profit + order.size * executed_price)
                    self.pl_list.append(-long_profit)

                self.filled_orders.remove(order)

    def trailing_loss_manager(self, perv_period_close):
        for order in self.filled_orders:
            updated_sl = perv_period_close * (1 + order.trailing_loss)
            if order.long:
                order.sl = max(order.sl or -np.inf, updated_sl)
            else:
                order.sl = min(order.sl or np.inf, updated_sl)

    def next(self, window_of_data):


    def start(self, pricedata):
        max = pricedata.shape[0] - window
        for i in range(0, max - 1):
            current_index = i + window
            self.current_period = pricedata.iloc[current_index:]
            indicator_values.append(self.next(pricedata.iloc[i:current_index]))
            price_changes.append(get_change(pricedata.iloc[current_index + 1]['High'], self.current_period.iloc[0]["Close"]))
        stats = self.stats()
        temp1 = rankdata(indicator_values)
        temp2 = rankdata(price_changes)
        stats["spearmanr"] = spearmanr(temp1, temp2)
        return stats

class Backtest:
    def __init__(self,equity,min_rrr,window,):
        self.min_rrr = min_rrr
        self.orders = []
        self.filled_orders = []
        self.pl_list = []
        self.window = window
        self.current_period = None
        self.equity_max = -np.inf
        self.equity_min = np.inf
        self.equity = equity

    def equity_adder(self, added_value):
        self.equity += added_value
        self.equity_max = max(self.equity_max, self.equity)
        self.equity_min = min(self.equity_min, self.equity)

    def get_equity(self):
        return self.equity

    def stats(self):
        stats = dict()
        profits = list(filter(lambda x: x > 0, self.pl_list))
        losses = list(filter(lambda x: x <= 0, self.pl_list))
        stats['max_drawback'] = self.equity_max - self.equity_min
        stats['avg_profit'] = np.nan
        stats['rate'] = np.nan
        stats['profit_factor'] = np.nan
        stats["equity"] = backtest.equity
        if profits:
            profit_sum = sum(profits)
            stats['avg_profit'] = profit_sum / len(self.pl_list)
            stats['rate'] = 1
            if losses:
                loss_sum = sum(losses)
                stats['profit_factor'] = profit_sum / loss_sum
                stats['rate'] = len(profits) / (len(profits) + len(losses))

        return stats

    def order_filler(self):
        for order in self.orders:
            order_equity = order.size * self.get_equity()
            price = self.current_period.iloc[0]['Open'] if order.pending_status else self.current_period.iloc[0][
                'Close']
            authorized_order_flag = False
            match order.pending_status:
                case Status.semi_pending:
                    order.pending_status = Status.pending
                    return 0
            if order.limit:
                if ((order.long and price <= order.limit) or (not order.long and price >= order.limit)):
                    authorized_order_flag = True
                else:
                    self.orders.remove(order)
            else:
                authorized_order_flag = True

            if authorized_order_flag:
                order.size = order_equity / price
                order.price = price
                order.trailing_loss = get_change(order.price, order.sl)
                self.equity_adder(-order_equity)
                self.orders.remove(order)
                self.filled_orders.append(order)

    def filled_order_manager(self):
        for order in self.filled_orders:
            executed_price = None
            if order.long:
                if order.sl >= self.current_period.iloc[0]['Low']:
                    executed_price = order.sl
                elif order.tp <= self.current_period.iloc[0]['High']:
                    executed_price = order.tp
            else:
                if order.sl <= self.current_period.iloc[0]['High']:
                    executed_price = order.sl
                elif order.tp >= self.current_period.iloc[0]['Low']:
                    executed_price = order.tp
            if executed_price:
                long_profit = order.size * executed_price - order.size * order.price
                if order.long:
                    self.equity_adder(order.size * executed_price)
                    self.pl_list.append(long_profit)
                else:
                    self.equity_adder(-long_profit + order.size * executed_price)
                    self.pl_list.append(-long_profit)

                self.filled_orders.remove(order)

    def trailing_loss_manager(self, perv_period_close):
        for order in self.filled_orders:
            updated_sl = perv_period_close * (1 + order.trailing_loss)
            if order.long:
                order.sl = max(order.sl or -np.inf, updated_sl)
            else:
                order.sl = min(order.sl or np.inf, updated_sl)

    def next(self, window_of_data):
        close_price = self.current_period.iloc[0]["Close"]
        perv_price = window_of_data.iloc[window_of_data.shape[0] - 2]['Close']
        self.trailing_loss_manager(perv_period_close=perv_price)
        self.filled_order_manager()
        sars, labels = sar_finder(
            price_feature=window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist())
        sar_strength_dict = dict(zip(sars, np.sum(labels, axis=0).tolist()))
        value, nb, na = indicator_value(window_of_data, sars, sar_strength_dict)
        strengths = list(sar_strength_dict.values())
        size = gaussmf(value, np.mean(strengths), np.std(strengths))
        long_rrr = (na - close_price) / (close_price - nb)

        color = None
        sl = None
        tp = None
        long = None
        limit = None

        if (value > 0 and long_rrr > self.min_rrr):
            limit = (self.min_rrr * nb + na) / (self.min_rrr + 1)
            sl = nb
            tp = na
            long = True
            color = 'g'
            print()
        elif (value < 0 and (1 / long_rrr) > self.min_rrr):
            limit = (self.min_rrr * na + nb) / (self.min_rrr + 1)
            sl = na
            tp = nb
            long = False
            color = 'r'
            print()
        if color:
            self.orders.append(Order(size=size / 2, price=None, sl=sl, tp=tp, limit=limit, long=long,
                                     pending_status=Status.semi_pending))
            self.orders.append(Order(size=size / 2, price=None, sl=sl, tp=tp, long=True))
            plot(window_of_data, hlines=dict(hlines=sars, colors=color, linestyle='-.'), type='candle')

        self.order_filler()
        return value

    def start(self, pricedata):
        max = pricedata.shape[0] - window
        indicator_values = []
        price_changes = []

        for i in range(0, max - 1):
            current_index = i + window
            self.current_period = pricedata.iloc[current_index:]
            indicator_values.append(self.next(pricedata.iloc[i:current_index]))
            price_changes.append(
                get_change(pricedata.iloc[current_index + 1]['High'], self.current_period.iloc[0]["Close"]))
        stats = self.stats()
        temp1 = rankdata(indicator_values)
        temp2 = rankdata(price_changes)
        stats["spearmanr"] = spearmanr(temp1, temp2)
        return stats


list_of_tickers = ['^GSPC', ]
# pricedata = download('AMZN', '2022-5-11', '2022-7-10' period = "6m")
data = download('^GSPC', period='1y')
data.to_csv('pricedata.csv')
data = pd.read_csv('pricedata.csv', parse_dates=True, index_col=0)
window = 180
backtest = Backtest(min_rrr=2, window=window, equity=10000)
stats = backtest.start(pricedata=data)
print(stats)
