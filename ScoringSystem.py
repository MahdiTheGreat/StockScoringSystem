import numpy as np
from kneed import KneeLocator
from matplotlib import pyplot as plt
import pandas as pd
from mplfinance import plot, make_addplot
from skfuzzy.membership import gaussmf
from skfuzzy import control as ctrl
import warnings
from fcmeans import FCM
from yfinance import download
from sklearn import linear_model
from enum import Enum
from scipy.stats import spearmanr, rankdata


# not pending is regular order, semi_pending is saved for next period and pending buys instrument at open price
class Status(Enum):
    not_pending = 0
    semi_pending = 1
    pending = 2


warnings.filterwarnings('ignore', 'No knee/elbow found', )


def scale(value, old_min, old_max):
    return (value - old_min) / (old_max - old_min)


def find_nearest(array, value):
    if not array: return None
    array = np.asarray(array)
    idx = (np.abs(array - value)).argmin()
    return array[idx]


def half_gaussian_membership(value, current_mean, current_std, right_sided):
    return list(
        map(lambda x: 1 if (x >= current_mean and right_sided) or (
                x <= current_mean and not right_sided) else gaussmf(x, current_mean,
                                                                    current_std), value))


def mean_std_atr(price_data):
    high_low = (price_data['High'] - price_data['Low']) / price_data['Low']
    cp = price_data['Close'].shift(-1)
    high_cp = (price_data['High'] - cp) / cp
    low_cp = (price_data['Low'] - cp) / cp
    df = pd.concat([high_low, high_cp, low_cp], axis=1)
    true_range = pd.Series(np.max(df, axis=1).tolist())
    return np.mean(true_range), np.std(true_range)


def cost(data_points, centers, m, uik):
    value = 0
    for i in range(len(data_points)):
        for j in range(len(uik[i])):
            value += np.power(uik[i][j], m) * np.power(np.linalg.norm(data_points[i] - centers[j]), 2)
    return value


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


def crossed_sars_detector(sars, open_price, close):
    crossed_sars = []
    for sar in sars:
        if (open_price < sar < close) or (close < sar < open_price): crossed_sars.append(sar)
    return crossed_sars


def get_change(current, previous):
    if current == previous:
        return 100.0
    try:
        return (current - previous) / previous
    except ZeroDivisionError:
        return 0


def indicator_value(input_data, sars, sar_strength_dict, min_position, bounce=False, sensitivity=3):
    mean, std = mean_std_atr(price_data=input_data)
    uptrend = True if input_data.iloc[-1]['Close'] > input_data.iloc[-1]['Open'] else False
    value = 0
    crossed_sars = crossed_sars_detector(sars, close=input_data.iloc[-1]['Close'], open_price=input_data.iloc[-1]['Open'])

    if crossed_sars:
        for sar in crossed_sars:
            # we first find how much the price has crossed sar and compare it with the average amount of movement
            crossed_amount = get_change(input_data.iloc[-1]['Close'], sar)
            input_value = get_change(crossed_amount, mean)
            value += fuzzy_cross_output(std, sensitivity, min_position, input_value) * sar_strength_dict[sar]

    elif bounce:
        if uptrend:
            candidates = list(filter(lambda sar: sar < input_data.iloc[-1]['Open'], sars))
            if candidates:
                nearest_sar_open = find_nearest(candidates, input_data.iloc[-1]['Open'])
                temp = fuzzy_cross_output(get_change(input_data.iloc[-1]['Close'], nearest_sar_open), mean, std,
                                          uptrend, sensitivity)
                value += temp
        if not uptrend:
            candidates = list(filter(lambda sar: sar > input_data.iloc[-1]['Close'], sars))
            if candidates:
                nearest_sar_close = find_nearest(candidates, input_data.iloc[-1]['Close'])
                temp = gaussmf(get_change(input_data.iloc[-1]['Close'], nearest_sar_close), 0, std) * sar_strength_dict[
                    nearest_sar_close]
                value += temp

    candidates = list(filter(lambda candidate: candidate < input_data.iloc[-1]['Close'], sars))
    nearest_sar_below_close = find_nearest(candidates, input_data.iloc[-1]['Close']) if candidates else \
        input_data.iloc[-1]['Close'] * (1 - mean)
    candidates = list(filter(lambda candidate: candidate > input_data.iloc[-1]['Close'], sars))
    nearest_sar_above_close = find_nearest(candidates, input_data.iloc[-1]['Close']) if candidates else \
        input_data.iloc[-1]['Close'] * (1 + mean)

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
    def __init__(self, equity, commission, backtest_window=1):
        self.current_period = None
        self.equity = equity
        self.commission = commission
        self.backtest_window = backtest_window
        self.equity_max = -np.inf
        self.equity_min = np.inf
        self.orders = []
        self.filled_orders = []
        self.pl_list = []

    def equity_adder(self, added_value):
        self.equity += added_value
        self.equity_max = max(self.equity_max, self.equity)
        self.equity_min = min(self.equity_min, self.equity)

    def get_equity(self):
        return self.equity

    def stats(self):
        stats_dict = dict()
        profits = list(filter(lambda x: x > 0, self.pl_list))
        losses = list(filter(lambda x: x <= 0, self.pl_list))
        stats_dict['max_drawback'] = self.equity_max - self.equity_min
        stats_dict['avg_profit'] = np.nan
        stats_dict['rate'] = np.nan
        stats_dict['profit_factor'] = np.nan
        stats_dict["equity"] = backtest.equity
        if profits:
            profit_sum = sum(profits)
            stats_dict['avg_profit'] = profit_sum / len(self.pl_list)
            stats_dict['rate'] = 1
            if losses:
                loss_sum = sum(losses)
                stats_dict['profit_factor'] = profit_sum / loss_sum
                stats_dict['rate'] = len(profits) / (len(profits) + len(losses))

        return stats_dict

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
                if (order.long and price <= order.limit) or (not order.long and price >= order.limit):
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
        pass

    def start(self, input_data):
        maximum = input_data.shape[0] - self.backtest_window
        for i in range(0, maximum - 1):
            current_index = i + self.backtest_window
            self.current_period = input_data.iloc[current_index:]
            self.next(input_data.iloc[i:current_index])
        stats_dict = self.stats()
        return stats_dict


def fuzzy_cross_output(std, sensitivity, min_position, input_value):
    mean = 0
    minimum = -std * sensitivity
    maximum = std * sensitivity
    X = np.arange(minimum, maximum, min_position)
    cross = ctrl.Antecedent(X, 'cross')
    signal = ctrl.Consequent(X, 'signal')
    cross['crossed_above'] = half_gaussian_membership(cross.universe, mean + sensitivity * std, std, True)
    cross['not_crossed'] = gaussmf(cross.universe, mean, std)
    cross['crossed_below'] = half_gaussian_membership(cross.universe, mean - sensitivity * std, std, False)

    signal['long'] = half_gaussian_membership(cross.universe, mean + sensitivity * std, std, True)
    signal['hold'] = gaussmf(cross.universe, mean, std)
    signal['short'] = half_gaussian_membership(cross.universe, mean - sensitivity * std, std, False)

    rule1 = ctrl.Rule(cross['crossed_above'], signal['long'])
    rule2 = ctrl.Rule(cross['not_crossed'], signal['hold'])
    rule3 = ctrl.Rule(cross['crossed_below'], signal['short'])

    signal_ctrl = ctrl.ControlSystem([rule1, rule2, rule3])
    signal_sim = ctrl.ControlSystemSimulation(signal_ctrl, clip_to_bounds=True)

    signal_sim.input['cross'] = minimum
    signal_sim.compute()
    output_min = signal_sim.output['signal']
    signal_sim.input['cross'] = maximum
    signal_sim.compute()
    output_max = signal_sim.output['signal']
    signal_sim.input['cross'] = input_value
    signal_sim.compute()
    return scale(signal_sim.output['signal'], output_min, output_max)


class ScoringSystem(Backtest):
    def __init__(self, equity, commission, backtest_window, min_rrr, min_position):
        self.min_rrr = min_rrr
        self.min_position = min_position
        self.date_value = dict()
        super(ScoringSystem, self).__init__(equity=equity, commission=commission, backtest_window=backtest_window)

    def next(self, window_of_data):
        close_price =self.current_period.iloc[0]["Close"]
        perv_price = window_of_data.iloc[window_of_data.shape[0] - 2]['Close']
        self.trailing_loss_manager(perv_period_close=perv_price)
        self.filled_order_manager()
        sars, labels = sar_finder(
            price_feature=window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist())
        sar_strength_dict = dict(zip(sars, np.sum(labels, axis=0).tolist()))
        value, nb, na = indicator_value(window_of_data, sars, sar_strength_dict, min_position=self.min_position)
        strengths = list(sar_strength_dict.values())
        size = gaussmf(value, np.mean(strengths), np.std(strengths))
        long_rrr = (na - close_price) / (close_price - nb)

        color = None
        sl = None
        tp = None
        long = None
        limit = None

        if value > 0 and long_rrr > self.min_rrr:
            limit = (self.min_rrr * nb + na) / (self.min_rrr + 1)
            sl = nb
            tp = na
            long = True
            color = 'g'
            print()
        elif value < 0 and (1 / long_rrr) > self.min_rrr:
            limit = (self.min_rrr * na + nb) / (self.min_rrr + 1)
            sl = na
            tp = nb
            long = False
            color = 'r'
            print()
        if color is not None:
            # self.date_value[]
            print()
            self.orders.append(Order(size=size / 2, price=None, sl=sl, tp=tp, limit=limit, long=long,
                                     pending_status=Status.semi_pending))
            self.orders.append(Order(size=size / 2, price=None, sl=sl, tp=tp, long=True))
            plot(window_of_data, hlines=dict(hlines=sars, colors=color, linestyle='-.'), type='candle')

        self.order_filler()
        print()
        return value

    def start(self, input_data):
        stats_dict = super(ScoringSystem, self).start(input_data)
        # temp1 = rankdata(indicator_values)
        # temp2 = rankdata(price_changes)
        # stats_dict["spearmanr"] = spearmanr(temp1, temp2)
        print()
        return stats_dict


# list_of_tickers = ['^GSPC']
price_data = download('AMZN', period="1y")
price_data.to_csv('price_data.csv')
data = pd.read_csv('price_data.csv', parse_dates=True, index_col=0)
window = 60
print()
backtest = ScoringSystem(min_rrr=2, backtest_window=window, equity=10000, commission=0, min_position=0.001)
stats = backtest.start(input_data=data)
print(stats)
