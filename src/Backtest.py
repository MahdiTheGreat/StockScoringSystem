from enum import Enum
from copy import deepcopy
from statistics import mean
import warnings
from kneed import KneeLocator
from pandas import concat,Series
from mplfinance import plot
from skfuzzy.membership import gaussmf
from skfuzzy import control as ctrl
from fcmeans import FCM
from Scale import*
from numpy.typing import NDArray
from pydantic import validate_arguments
import numpy as np
from numpy.linalg import norm
from Get_Change import*
from scipy.stats import spearmanr, rankdata
from math import isnan,floor
import tqdm


# not pending is regular order, semi_pending is saved for next period and pending buys instrument at open price
class OrderStatus(Enum):
    not_pending = 0
    semi_pending = 1
    pending = 2
    # done=3

class FCM_sar(FCM):

    @validate_arguments(config=dict(arbitrary_types_allowed=True))
    def fit(self, X: NDArray) -> None:
        """Train the fuzzy-c-means model
        Args:
            X (NDArray): Training instances to cluster.
        """
        self.rng = np.random.default_rng(self.random_state)
        n_samples = X.shape[0]
        self.u = self.rng.uniform(size=(n_samples, self.n_clusters))
        self.u = self.u / np.tile(self.u.sum(axis=1)[np.newaxis].T, self.n_clusters)
        for _ in tqdm.tqdm(
                range(self.max_iter), desc="Training", disable=not self.verbose
        ):
            if hasattr(self,'_centers'):
             _centers_old=deepcopy(self._centers)
             self._centers = FCM._next_centers(X, self.u, self.m)
             self.u = self.soft_predict(X)
             # Stopping rule
             if self.stopping_rule(_centers_old):
                 break
            else:
                self._centers = FCM._next_centers(X, self.u, self.m)
                self.u = self.soft_predict(X)

        self.trained = True

    def set_precision(self,precision):
        self.__precision = precision

    def stopping_rule(self,_centers_old):
        diffs=np.abs(_centers_old - self._centers)
        temp=True if sum([False if diff<10**-self.__precision else True for diff in diffs])==0 else False
        return temp

def find_nearest(array, value):
    if not array: return None
    array = np.asarray(array)
    idx = (abs(array - value)).argmin()
    return array[idx]

def half_gaussian_membership(value, current_mean, current_std, right_sided):
    return list(
        map(lambda x: 1 if (x >= current_mean and right_sided) or (
                x <= current_mean and not right_sided) else gaussmf(x, current_mean,
                                                                    current_std), value))

def cost(data_points, centers, m, uik):
    value = 0
    for i in range(len(data_points)):
        for j in range(len(uik[i])):
            value += (uik[i][j]**m) * (norm(data_points[i] - centers[j])**2)
    return value

class ScoringSystem():
    def __init__(self,precision):
        self.__precision = precision

    def run(self,window_of_data,plot_sars=False):
        sars, U = self.sar_finder(
            price_feature=np.asarray(window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist()))
        sar_strength_dict = dict(zip(sars, np.average(U, axis=0, weights=[i for i in range(1, U.shape[0] + 1)])))
        value, nb, na = self.score_calculator(window_of_data, sars, sar_strength_dict)
        strengths = list(sar_strength_dict.values())
        size = half_gaussian_membership([value], mean(strengths), 2 * np.std(strengths), right_sided=True)[0]
        # plot(window_of_data, hlines=dict(hlines=sars, colors='b', linestyle='-.'), type='candle',style='charles',scale_padding=0.2)
        if plot_sars:plot(window_of_data, hlines=dict(hlines=sars, colors='b', linestyle='-.'), type='candle',style='charles')
        return value,size,nb,na

    def get_precision(self):
        return self.__precision

    def crossed_sars_detector(self,sars, open_price, close_price):
        crossed_sars = []
        for sar in sars:
            if (open_price < sar < close_price) or (close_price < sar < open_price): crossed_sars.append(sar)
        return crossed_sars

    def sar_finder(self,price_feature, show_plot=False):
        centroids = None
        U = None
        score = []
        price_feature = np.asarray(price_feature).reshape(-1, 1)
        k = 0
        m = 2
        knee = None

        while knee is None:
            k += 1
            # fcm = FCM(n_clusters=k, m=m)
            fcm=FCM_sar(n_clusters=k, m=m)
            fcm.set_precision(self.get_precision())
            fcm.fit(price_feature)
            temp_U = fcm.soft_predict(price_feature)
            fcm_cost = cost(price_feature, fcm.centers, m, temp_U)
            score.append(fcm_cost)

            if len(score) > 2:
                kneelocator = KneeLocator([i + 1 for i in range(len(score))], score, S=1.0, curve="convex",
                                          direction="decreasing")
                knee = kneelocator.knee
                if knee is None:
                    centroids = fcm.centers
                    U = temp_U
                elif show_plot:
                    kneelocator.plot_knee()

        return centroids.flatten().tolist(), U

    def score_calculator(self,input_data, sars, sar_strength_dict):
        mean, std = self.mean_std_atr(price_data=input_data)
        uptrend = True if input_data.iloc[-1]['Close'] > input_data.iloc[-1]['Open'] else False
        value = 0
        crossed_sars = self.crossed_sars_detector(sars, close_price=input_data.iloc[-1]['Close'],
                                             open_price=input_data.iloc[-1]['Open'])
        for sar in crossed_sars:
            # we first find how much the price has crossed sar and compare it with the average amount of movement
            crossed_amount = get_change(input_data.iloc[-1]['Close'], sar)
            fuzzy_value = self.fuzzy_cross_output(mean, std, 1, crossed_amount)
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

    def fuzzy_cross_output(self,mean, std, sensitivity, input_value):
        minimum = mean - std * sensitivity
        maximum = mean + std * sensitivity
        X = np.arange(minimum, maximum, 10**-self.get_precision())
        cross = ctrl.Antecedent(X, 'cross')
        signal = ctrl.Consequent(X, 'signal')
        cross['crossed_above'] = half_gaussian_membership(cross.universe, mean + sensitivity * std, std, True)
        cross['not_crossed'] = gaussmf(cross.universe, mean, std)
        cross['crossed_below'] = half_gaussian_membership(cross.universe, mean - sensitivity * std, std, False)
        # cross.view()

        signal['long'] = half_gaussian_membership(cross.universe, sensitivity * std, std, True)
        signal['hold'] = gaussmf(cross.universe, mean, std)
        signal['short'] = half_gaussian_membership(cross.universe, sensitivity * std, std, False)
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
        current_output = signal_sim.output['signal']
        temp = nan
        try:
            temp = scale(current_output, output_min, output_max)
        except Value_not_in_range as e:
            if e.below_range:
                return 0
            else:
                return 1
        finally:
            return 0 if isnan(temp) else temp

    def mean_std_atr(self,price_data):
        high_low = (price_data['High'] - price_data['Low']) / price_data['Low']
        cp = price_data['Close'].shift(-1)
        high_cp = (price_data['High'] - cp) / cp
        low_cp = (price_data['Low'] - cp) / cp
        df = concat([high_low, high_cp, low_cp], axis=1)
        true_range = Series(np.max(df, axis=1).tolist())
        return mean(true_range), np.std(true_range)


class Order:
    def __init__(self, size, sl, tp, long, limit=None, order_status=OrderStatus.not_pending):
        self.__size = size
        # size is initially the amount of capital used to buy but eventually it becomes the amount of equity
        self.__price = None
        # price is initially None and gets assigned a value after the order is filled
        self.__sl = sl
        #tp gets replaced with the price that the position was closed
        self.__tp = tp
        self.__limit = limit
        self.__long = long
        self.__order_status = order_status
        # self.__trailing_loss = None
    
    def get_status(self):
        return self.__order_status

    def close(self, current_period):
        executed_price = None
        order_balance = None

        if self.__long:
            # first stop loss gets checked because simulation is pessimistic
            if self.__sl >= current_period.iloc[0]['Low']:
                executed_price = self.__sl
                print("sl reached at " + str(self.__sl))

            elif self.__tp <= current_period.iloc[0]['High']:
                executed_price = self.__tp
                print("tp reached " + str(self.__tp))

        else:
            if self.__sl <= current_period.iloc[0]['High']:
                executed_price = self.__sl
                print("sl reached at " + str(self.__sl))
            elif self.__tp >= current_period.iloc[0]['Low']:
                executed_price = self.__tp
                print("tp reached at " + str(self.__tp))
                
        if executed_price is not None:
            print("with the price difference of " + str(get_change(executed_price, self.__price)))
            self.__tp = executed_price
            # self.__order_status=OrderStatus.done
            pl = self.get_cash_profit()
            if self.__long:
                order_balance = self.__size * executed_price
            else:
                # basically in shorting we free up the money we put up as deposit and also get the profit or loss
                order_balance = pl + self.__size * self.__price
        return order_balance
    
    def get_cash_profit(self):
        profit=self.__size * self.__tp - self.__size * self.__price
        return profit if self.__long else -profit
    
    def get_percent_profit(self):
        profit=get_change(self.__tp, self.__price)
        return profit if self.__long else -profit
        
    def get_size(self):
        return self.__size

    def get_price(self):
        return self.__price

    def is_long(self):
        return self.__long

    def fill(self, balance, current_period):
        # size is the total percentage of the balance being used
        close_price = current_period.iloc[0]['Close']
        open_price = current_period.iloc[0]['Open']
        price = close_price
        match self.__order_status:
            case OrderStatus.semi_pending:
                self.__order_status = OrderStatus.pending
                return False
            case OrderStatus.pending:
                price = open_price
            
        if self.__limit is not None:
            if (self.__long and price > self.__limit) or \
                    (not self.__long and price < self.__limit):
                # by returning None we say that order should be  removed
                # because limit orders are usually valid for one period
                return False
        #we don't support fraction trading
        self.__size = floor(self.__size * balance / price)
        order_value = self.__size*price
        self.__price = price
        # self.__trailing_loss = get_change(self.__price, self.__sl)
        return True

    def update_sl(self, perv_period_close):

        new_sl = perv_period_close * (1 + get_change(self.__price, self.__sl))

        if self.__long:

            self.__sl = np.max(np.asarray([new_sl,self.__sl]))
        else:
            self.__sl = np.min(np.asarray([new_sl,self.__sl]))

    def get_order_value(self, current_period, optimistic):
        low_price = current_period.iloc[0]['Low']
        high_price = current_period.iloc[0]['High']
        # we use optimistic when we want to get max_equity
        potential_exe_price = None
        if self.__long:

            potential_exe_price = high_price if optimistic else low_price
        else:
            potential_exe_price = low_price if optimistic else high_price
        # potential_exe_price is the price we would execute to get order equity
        base_value = self.__size * potential_exe_price

        if self.__long:
            return base_value
        else:
            short_price_diff = self.__size * (self.__price - potential_exe_price)
            return base_value + short_price_diff


class Backtest:
    def __init__(self,balance, commission, backtest_window, min_rrr, precision):
        self.__balance = balance
        self.__commission = commission
        self.__backtest_window = backtest_window
        self.__min_rrr = min_rrr
        self.__precision = precision
        self.__current_period = None
        self.current_index = None
        self.__value_max = -np.inf
        self.__value_min = np.inf
        self.__orders = []
        self.__filled_orders = []
        self.__order_logs=[]

    def get_orders(self):
        return deepcopy(self.__orders)

    def get_filled_orders(self):
        return deepcopy(self.__filled_orders)

    def get_min_rrr(self):
        return self.__min_rrr

    def get_precision(self):
        return self.__precision

    def get_balance(self):
        return self.__balance

    def get_window(self):
        return self.__backtest_window

    def collect_data(self):
        pass

    def __balance_adder(self, added_balance):
        self.__balance += added_balance
        current_max_value = self.__balance + sum(
            list(map(lambda x: x.get_order_value(self.__current_period, True), self.__filled_orders)))
        current_min_value = self.__balance + sum(
            list(map(lambda x: x.get_order_value(self.__current_period, False), self.__filled_orders)))
        self.__value_max = np.max(np.asarray([self.__value_max,current_max_value]))
        self.__value_min = np.min(np.asarray([self.__value_min,current_min_value]))

    def __next(self, window_of_data):
        close_price = self.__current_period.iloc[0]["Close"]
        perv_price = window_of_data.iloc[window_of_data.shape[0] - 2]['Close']
        self.__filled_orders_updater(perv_price)
        # then we make the new orders based on a strategy
        orders_temp = self.orders_maker(window_of_data, close_price)
        self.__orders_updater(orders_temp)

    def __filled_orders_updater(self,perv_price):
        # first we update stop losses of orders
        # then we manage the orders which have been filled and see if their stop losses or take profits have been
        # reached and remove them from the filled orders list
        for filled_order in self.__filled_orders:
            filled_order.update_sl(perv_price)
            if self.__filled_orders_filter(filled_order)==False:
                self.__order_logs.append(deepcopy(filled_order))
                self.__filled_orders.remove(filled_order)

    def __filled_orders_filter(self, order):
        order_balance = order.close(self.__current_period)
        if order_balance is not None:
            self.__balance_adder(order_balance)
            return False
        else:
            return True


    def __orders_updater(self, posted_orders):
        # if any orders were made, we add them to the orders list
        self.__orders.extend(posted_orders)
        # then we try to fill the orders in the order list by updating the list and moving filled orders
        # to filled order list
        self.__orders = [order for order in self.__orders if self.__orders_filter(order)]
        self.collect_data()


    def __orders_filter(self, order):
        if order.fill(self.get_balance(), self.__current_period):
            self.__filled_orders.append(deepcopy(order))
            self.__balance_adder(-order.get_size()*order.get_price())
            return False
        else:
            return True

    def stats(self):
        stats_dict = dict()
        pl_list=[order.get_cash_profit() for order in self.__order_logs]
        profits = list(filter(lambda x: x > 0, pl_list))
        losses = list(filter(lambda x: x <= 0, pl_list))
        stats_dict["trades"] = len(pl_list)
        # these were removed because they didn't offer any additional information
        # stats_dict['value_max'] = self.__value_max if self.__value_max!=-np.inf else nan
        # stats_dict['value_min'] = self.__value_min if self.__value_min!=np.inf else nan

        stats_dict['max_drawback'] = self.__value_max - self.__value_min if self.__value_max!=-np.inf else nan
        stats_dict['avg_profit'] = nan
        stats_dict['rate'] = nan
        stats_dict['profit_factor'] = nan
        stats_dict["balance"] = self.__balance + sum([order.get_order_value(self.__current_period, False)
                                                      for order in self.__filled_orders])
        pl_percent_list=[order.get_percent_profit() for order in self.__order_logs]
        stats_dict["avg_pl_percent"] = mean(pl_percent_list) if pl_percent_list else nan
        stats_dict["avg_position_size"] = mean(pl_percent_list) if pl_percent_list else nan
        # these were removed because they didn't offer any additional information
        # stats_dict["profits sum"] = 0
        # stats_dict["losses sum"] = 0

        profits_sum=0
        loses_sum=0
        if len(profits) + len(losses) != 0:
            stats_dict['rate'] = len(profits) / (len(profits) + len(losses))
            if profits:
                profits_sum=sum(profits)
                stats_dict['avg_profit'] =profits_sum / len(pl_list)
                if losses:
                    loses_sum=abs(sum(losses))
                    stats_dict['profit_factor'] = profits_sum / loses_sum
        stats_dict["profits"] = profits_sum + loses_sum

        short_count=sum(order.is_long()==False for order in self.__order_logs)
        long_count=sum(order.is_long() for order in self.__order_logs)
        stats_dict["lsr"]=short_count/long_count if long_count!=0 else np.nan
        return stats_dict

    def orders_maker(self, window_of_data, close_price):
        pass

    def start(self, input_data):
        if input_data is None or input_data.shape[0] <= self.__backtest_window:
            # raise Exception("error because data is smaller than window")
            return nan
        # the reason we do the first round separately is that there are no filled orders yet and there
        # is no need for trailing stop loss yet. also if our window size is one, this also prevents any problem.
        end = input_data.shape[0] - self.__backtest_window +1

        self.current_index = self.__backtest_window - 1
        # the reason we used double [] in iloc is because we want the output to be a dataframe as well
        self.__current_period = input_data.iloc[[self.current_index]]
        orders_maker_data = input_data.iloc[0:self.current_index + 1]
        orders_temp = self.orders_maker(orders_maker_data, self.__current_period.iloc[0]["Close"])
        self.__orders_updater(orders_temp)
        beginning = self.current_index + 1
        pass
        for i in range(beginning, end):
            self.current_index = i + self.__backtest_window - 1
            # by using double brackets we get a dataframe when we select a single row rather than a series
            self.__current_period = input_data.iloc[[self.current_index]]
            self.__next(input_data.iloc[i:self.current_index + 1])
        stats_dict = self.stats()
        return stats_dict


warnings.filterwarnings('ignore', 'No knee/elbow found' )

class ScoringSystemBacktest(Backtest):

    def __init__(self,balance, commission, backtest_window, min_rrr, precision):
        self.__index_value=[]
        self.__scoring_system=ScoringSystem(precision=precision)
        self.__nb=None
        self.__na=None
        self.__size=None
        self.__value=None
        super(ScoringSystemBacktest, self).__init__(balance=balance, commission=commission, backtest_window=backtest_window,
                                            min_rrr=min_rrr,precision=precision)


    def price_change(self,window_priceData):
        temp = list(window_priceData)
        max_length = len(temp) - 1
        return temp[max_length] - temp[max_length - 1]

    def orders_maker(self, window_of_data, close_price):
        orders = []
        min_rrr = super(ScoringSystemBacktest, self).get_min_rrr()
        self.__value, self.__size, self.__nb, self.__na=self.__scoring_system.run(window_of_data)
        if self.__size*self.get_balance()<pow(10,-self.get_precision()):
            return orders
        else:
            self.__index_value.append((self.current_index, self.__value))
        long_rrr = (self.__na - close_price) / (close_price - self.__nb)
        if self.__size !=0:
            color = None
            sl = None
            tp = None
            long = None
            limit = None
            short_rrr = (1 / long_rrr)
            if self.__value > 0 and long_rrr > min_rrr:
                limit = (min_rrr * self.__nb + self.__na) / (min_rrr + 1)
                sl = self.__nb
                tp = self.__na
                long = True
                color = 'g'
            elif self.__value < 0 and short_rrr > min_rrr:
                limit = (min_rrr * self.__na + self.__nb) / (min_rrr + 1)
                sl = self.__na
                tp = self.__nb
                long = False
                color = 'r'
            if color is not None:
                if self.__size/2<self.get_precision():
                    orders.append(Order(size=self.__size, sl=sl, tp=tp, long=True))
                else:
                 orders.append(Order(size=self.__size / 2, sl=sl, tp=tp, limit=limit, long=long,
                                     order_status=OrderStatus.semi_pending))
                 orders.append(Order(size=self.__size / 2, sl=sl, tp=tp, long=True))
                message= "long orders is created" if long else "short orders is created"
                message+=" with tp and sl "+str(tp)+" "+str(sl)+" and with buy price of "+str(close_price)
                message+=" with the size of "+str(self.__size)
                print(message)
                # plot(window_of_data, hlines=dict(hlines=[self.__nb, self.__na], colors=color, linestyle='-.'), type='candle',style='charles')

        return orders

    def comment_maker(self):
        tp=self.__na if self.__value>0 else self.__nb
        sl=(self.__na,self.__nb) and (tp)
        comment="recommend to "
        if self.__value>0:comment+='long'
        else:comment+='short'
        comment+='with '+str(self.__size)+" of capital with tp of "+str(tp)+' and sl of '+str(sl)
        return comment

    def start(self, input_data,comment=False):
        stats_dict = super(ScoringSystemBacktest, self).start(input_data)
        values=[]
        price_changes=[]
        for index_value in self.__index_value:
            index=index_value[0]
            if index+1<input_data.shape[0]:
                price_changes.append(get_change(input_data.iloc[index+1]['Close'],input_data.iloc[index]['Close']))
                values.append(index_value[1])
        #the reason we add to the window is because we want to calculate the price changes
        stats_dict["spearmanr"] =spearmanr(rankdata(values).tolist(), rankdata(price_changes).tolist()).correlation
        stats_dict['size']=self.__size
        stats_dict['na']=self.__na
        stats_dict['nb'] = self.__nb
        # the reason we add the name to the statis dict is that we can use the Dataframe function to
        # create a dataframe based on a dict as opposed to using from_dict
        stats_dict = {key: round(stats_dict[key],self.get_precision()) for key in stats_dict.keys()}
        if comment:stats_dict['comment']=self.comment_maker()
        return stats_dict



