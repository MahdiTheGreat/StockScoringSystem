
import warnings
from kneed import KneeLocator
# from matplotlib import pyplot as plt
from pandas import concat,Series
# from mplfinance import plot, make_addplot, make_mpf_style, figure
from skfuzzy.membership import gaussmf
from skfuzzy import control as ctrl
from fcmeans import FCM
from Scale import scale,Value_not_in_range
from numpy import asarray,abs,arange,linalg,power,max,mean,std,nan
from numpy.ma import average
from Get_Change import get_change
import Backtest
from scipy.stats import spearmanr, rankdata
from math import isnan

warnings.filterwarnings('ignore', 'No knee/elbow found', )

def find_nearest(array, value):
    if not array: return None
    array = asarray(array)
    idx = (abs(array - value)).argmin()
    return array[idx]


def half_gaussian_membership(value, current_mean, current_std, right_sided):
    return list(
        map(lambda x: 1 if (x >= current_mean and right_sided) or (
                x <= current_mean and not right_sided) else gaussmf(x, current_mean,
                                                                    current_std), value))


def crossed_sars_detector(sars, open_price, close_price):
    crossed_sars = []
    for sar in sars:
        if (open_price < sar < close_price) or (close_price < sar < open_price): crossed_sars.append(sar)
    return crossed_sars


def sar_finder(price_feature, show_plot=False):
    centroids = None
    labels = None
    score = []
    price_feature = asarray(price_feature).reshape(-1, 1)
    k = 0
    m = 2
    knee = None

    while knee is None:
        k += 1
        fcm = FCM(n_clusters=k, m=m)
        fcm.fit(price_feature)
        temp_labels = fcm.soft_predict(price_feature)
        fcm_cost = cost(price_feature, fcm.centers, m, temp_labels)
        score.append(fcm_cost)

        if len(score) > 2:
            kneelocator = KneeLocator([i + 1 for i in range(len(score))], score, S=1.0, curve="convex",
                                      direction="decreasing")
            knee = kneelocator.knee
            if knee is None:
                centroids = fcm.centers
                labels = temp_labels
            elif show_plot:
                kneelocator.plot_knee()

    return centroids.flatten().tolist(), labels

def indicator_value(input_data, sars, sar_strength_dict, precision,):
    mean, std = mean_std_atr(price_data=input_data)
    uptrend = True if input_data.iloc[-1]['Close'] > input_data.iloc[-1]['Open'] else False
    value = 0
    crossed_sars = crossed_sars_detector(sars, close_price=input_data.iloc[-1]['Close'],
                                         open_price=input_data.iloc[-1]['Open'])
    for sar in crossed_sars:
        # we first find how much the price has crossed sar and compare it with the average amount of movement
        crossed_amount = get_change(input_data.iloc[-1]['Close'], sar)
        fuzzy_value = fuzzy_cross_output(mean, std, 1, precision, crossed_amount)
        strength = sar_strength_dict[sar]
        value += fuzzy_value * strength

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

def fuzzy_cross_output(mean, std, sensitivity, precision, input_value):
    minimum = mean - std * sensitivity
    maximum = mean + std * sensitivity
    X = arange(minimum, maximum,pow(10,-precision))
    cross = ctrl.Antecedent(X, 'cross')
    signal = ctrl.Consequent(X, 'signal')
    cross['crossed_above'] = half_gaussian_membership(cross.universe, mean + sensitivity * std, std, True)
    cross['not_crossed'] = gaussmf(cross.universe, mean, std)
    cross['crossed_below'] = half_gaussian_membership(cross.universe, mean - sensitivity * std, std, False)
    # cross.view()

    signal['long'] = half_gaussian_membership(cross.universe,sensitivity * std, std, True)
    signal['hold'] = gaussmf(cross.universe, mean, std)
    signal['short'] = half_gaussian_membership(cross.universe,sensitivity * std, std, False)
    # signal.view()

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
    current_output=signal_sim.output['signal']
    temp=nan
    try:
     temp=scale(current_output, output_min, output_max)
    except Value_not_in_range as e:
        if e.below_range:
            return 0
        else:
            return 1
    finally:
        return 0 if isnan(temp) else temp


def mean_std_atr(price_data):
    high_low = (price_data['High'] - price_data['Low']) / price_data['Low']
    cp = price_data['Close'].shift(-1)
    high_cp = (price_data['High'] - cp) / cp
    low_cp = (price_data['Low'] - cp) / cp
    df = concat([high_low, high_cp, low_cp], axis=1)
    true_range = Series(max(df, axis=1).tolist())
    return mean(true_range), std(true_range)


def cost(data_points, centers, m, uik):
    value = 0
    for i in range(len(data_points)):
        for j in range(len(uik[i])):
            value += power(uik[i][j], m) * power(linalg.norm(data_points[i] - centers[j]), 2)
    return value


def price_change(window_priceData):
    temp=list(window_priceData)
    max_length = len(temp)-1
    return temp[max_length] - temp[max_length-1]


class ScoringSystem(Backtest.Backtest):

    def __init__(self, balance, commission, backtest_window, min_rrr, precision):
        self.__index_value=[]
        super(ScoringSystem, self).__init__(balance=balance, commission=commission, backtest_window=backtest_window,
                                            min_rrr=min_rrr,precision=precision)

    def order_maker(self, window_of_data, close_price):
        orders = []
        min_rrr = super(ScoringSystem, self).get_min_rrr()
        sars, labels = sar_finder(
            price_feature=asarray(window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist()))
        sar_strength_dict = dict(zip(sars, average(labels,axis=0,weights=[i for i in range(1,labels.shape[0]+1)])))
        value, nb, na = indicator_value(window_of_data, sars, sar_strength_dict, precision=self.get_precision())
        strengths = list(sar_strength_dict.values())
        size = half_gaussian_membership([value], mean(strengths), 2 * std(strengths), right_sided=True)[0]
        if value == 0 or size*self.get_balance()<pow(10,-self.get_precision()):
            return orders
        else:
            self.__index_value.append((self.current_index, value))
        long_rrr = (na - close_price) / (close_price - nb)
        # plot(window_of_data, hlines=dict(hlines=sars, colors='b', linestyle='-.'), type='candle', scale_padding=0.2)
        if size !=0:
            color = None
            sl = None
            tp = None
            long = None
            limit = None
            short_rrr = (1 / long_rrr)
            if value > 0 and long_rrr > min_rrr:
                limit = (min_rrr * nb + na) / (min_rrr + 1)
                sl = nb
                tp = na
                long = True
                color = 'g'
            elif value < 0 and short_rrr > min_rrr:
                limit = (min_rrr * na + nb) / (min_rrr + 1)
                sl = na
                tp = nb
                long = False
                color = 'r'
            if color is not None:
                orders.append(Backtest.Order(size=size / 2, sl=sl, tp=tp, limit=limit, long=long,
                                    pending_status=Backtest.Order_status.semi_pending))
                orders.append(Backtest.Order(size=size / 2, sl=sl, tp=tp, long=True))
                message= "long orders is created" if long else "short orders is created"
                message+="with tp and sl "+str(tp)+" "+str(sl)+" and with buy price of "+str(close_price)
                message+="with the size of "+str(size)
                print(message)
                # plot(window_of_data, hlines=dict(hlines=[nb, na], colors=color, linestyle='-.'), type='candle',scale_padding=0.2)
        return orders

    def start(self, input_data):
        stats_dict = super(ScoringSystem, self).start(input_data)
        values=[]
        price_changes=[]
        for index_value in self.__index_value:
            index=index_value[0]
            if index+1<input_data.shape[0]:
                price_changes.append(get_change(input_data.iloc[index+1]['Close'],input_data.iloc[index]['Close']))
                values.append(index_value[1])
        #the reason we add to the window is because we want to calculate the price changes
        stats_dict["spearmanr"] =spearmanr(rankdata(values).tolist(), rankdata(price_changes).tolist()).correlation
        return stats_dict


