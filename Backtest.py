from numpy import inf, nan
from enum import Enum
from copy import deepcopy
from Get_Change import get_change
from statistics import mean
from math import floor


# not pending is regular order, semi_pending is saved for next period and pending buys instrument at open price
class Order_status(Enum):
    not_pending = 0
    semi_pending = 1
    pending = 2


class Order:
    def __init__(self, size, sl, tp, long, limit=None, pending_status=Order_status.not_pending):
        self.__size = size
        # size is initially the amount of capital used to buy but eventually it becomes the amount of equity
        self.__price = None
        # price is initially None and gets assigned a value after the order is filled
        self.__sl = sl
        self.__tp = tp
        self.__limit = limit
        self.__long = long
        self.__pending_status = pending_status
        self.__lock = True
        self.__trailing_loss = None

    def get_size(self):
        return self.__size

    def get_price(self):
        return self.__price

    def fill(self, balance, current_period):
        # size is the total percentage of the balance being used
        close_price = current_period.iloc[0]['Close']
        open_price = current_period.iloc[0]['Open']
        price = close_price
        size = self.__size
        match self.__pending_status:
            case Order_status.semi_pending:
                self.__pending_status = Order_status.pending
                return 0, 0
            case Order_status.pending:
                price = open_price

        if self.__limit is not None:
            if (self.__long and price > self.__limit) or \
                    (not self.__long and price < self.__limit):
                # by returning None we say that order should be  removed
                # because limit orders are usually valid for one period
                return None, None

        #we don't support fraction trading
        self.__size = floor(self.__size * balance / price)
        order_value = self.__size*price
        self.__price = price
        self.__trailing_loss = get_change(self.__price, self.__sl)
        return order_value, size

    def order_check(self, current_period):
        executed_price = None
        order_balance = None
        pl = None
        pl_percent = None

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
            pl = self.__size * executed_price - self.__size * self.__price
            pl_percent = get_change(executed_price, self.__price)
            if self.__long:
                order_balance = self.__size * executed_price
            else:
                # basically in shorting we free up the money we put up as deposit and also get the profit or loss
                order_balance = -pl + self.__size * self.__price
                pl = -pl
                pl_percent = -pl_percent

            # filled_orders.remove(order)
        return order_balance, pl, pl_percent

    def update_sl(self, perv_period_close):

        new_sl = perv_period_close * (1 + self.__trailing_loss)

        if self.__long:
            self.__sl = max(new_sl, self.__sl)
        else:
            self.__sl = min(new_sl, self.__sl)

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
    def __init__(self, balance, commission, backtest_window, min_rrr, precision):
        self.__balance = balance
        self.__commission = commission
        self.__backtest_window = backtest_window
        self.__min_rrr = min_rrr
        self.__precision = precision

        self.__current_period = None
        self.current_index = None
        self.__value_max = -inf
        self.__value_min = inf
        self.__orders = []
        self.__filled_orders = []
        self.__pl_list = []
        self.__pl_percent_list = []

        self.__position_sizes = []

    def get_min_rrr(self):
        return self.__min_rrr

    def get_precision(self):
        return self.__precision

    def get_orders(self):
        return deepcopy(self.__orders)

    def get_filled_orders(self):
        return deepcopy(self.__filled_orders)

    def get_balance(self):
        return self.__balance

    def get_window(self):
        return self.__backtest_window

    def __balance_adder(self, added_balance):
        self.__balance += added_balance
        current_max_value = self.__balance + sum(
            list(map(lambda x: x.get_order_value(self.__current_period, True), self.__filled_orders)))
        current_min_value = self.__balance + sum(
            list(map(lambda x: x.get_order_value(self.__current_period, False), self.__filled_orders)))
        self.__value_max = max(self.__value_max, current_max_value)
        self.__value_min = min(self.__value_min, current_min_value)

    def __orders_filler(self, order):
        order_value, size = order.fill(self.get_balance(), self.__current_period)
        if order_value is None or order_value != 0:
            if order_value is not None:
                self.__position_sizes.append(size)
                self.__filled_orders.append(order)
                self.__balance_adder(-order_value)
            return False
        else:
            return True

    def order_updater(self, posted_orders):
        # if any orders were made, we add them to the orders list
        if posted_orders is not None:
            self.__orders.extend(posted_orders)
        # then we try to fill the orders in the order list by updating the list and moving filled orders
        # to filled order list
        self.__orders = [order for order in self.__orders if self.__orders_filler(order)]
        self.collect_data()

    def __filled_orders_filter(self, order):
        order_balance, pl, pl_percent = order.order_check(self.__current_period)
        if order_balance is not None:
            self.__pl_percent_list.append(pl_percent)
            self.__balance_adder(order_balance)
            self.__pl_list.append(pl)
            return False
        else:
            return True

    def stats(self):
        stats_dict = dict()
        profits = list(filter(lambda x: x > 0, self.__pl_list))
        losses = list(filter(lambda x: x <= 0, self.__pl_list))
        stats_dict["trades"] = len(self.__pl_list)
        stats_dict['value_max'] = self.__value_max if self.__pl_list else nan
        stats_dict['value_min'] = self.__value_min if self.__pl_list else nan
        stats_dict['max_drawback'] = stats_dict['value_max'] - stats_dict['value_min'] if self.__pl_list else nan
        stats_dict['avg_profit'] = nan
        stats_dict['rate'] = nan
        stats_dict['profit_factor'] = nan
        stats_dict["balance"] = self.__balance + sum([order.get_order_value(self.__current_period, False)
                                                      for order in self.__filled_orders])
        stats_dict["avg_pl_percent"] = mean(self.__pl_percent_list) if self.__pl_percent_list else nan
        stats_dict["avg_position_size"] = mean(self.__position_sizes) if self.__position_sizes else nan
        stats_dict["profits sum"] = 0
        stats_dict["losses sum"] = 0

        if len(profits) + len(losses) != 0:
            stats_dict['rate'] = len(profits) / (len(profits) + len(losses))
            if profits:
                stats_dict["profits sum"] = sum(profits)
                stats_dict['avg_profit'] = stats_dict["profits sum"] / len(self.__pl_list)
                if losses:
                    stats_dict["losses sum"] = sum(losses)
                    stats_dict['profit_factor'] = stats_dict["profits sum"] / abs(stats_dict["losses sum"])
        stats_dict["profits"] = stats_dict["profits sum"] + stats_dict["losses sum"]
        for k in stats_dict.keys():
            stats_dict[k] =round(stats_dict[k],self.__precision)
        return stats_dict

    def __next(self, window_of_data):
        close_price = self.__current_period.iloc[0]["Close"]
        perv_price = window_of_data.iloc[window_of_data.shape[0] - 2]['Close']
        # first we update stop losses of orders
        for filled_order in self.__filled_orders:
            filled_order.update_sl(perv_price)
        # map(lambda x: x.update_sl(perv_price), self.__filled_orders)
        # then we manage the orders which have been filled and see if their stop losses or take profits have been
        # reached and remove them from the filled orders list
        self.__filled_orders = [filled_order for filled_order in self.__filled_orders
                                if self.__filled_orders_filter(filled_order)]

        # then we make the new orders based on a strategy
        orders_temp = self.order_maker(window_of_data, close_price)

        self.order_updater(orders_temp)

    def order_maker(self, window_of_data, close_price):
        pass

    def collect_data(self):
        pass

    def start(self, input_data):
        if input_data is None or input_data.shape[0] < self.__backtest_window:
            # raise Exception("error becasue data is smaller than window")
            return nan
        # the reason we do the first round seperately is because there are no filled orders yet and there
        # is no need for trailing stop loss yet. also if our window size is one, this also prevents any problem.
        end = input_data.shape[0] - self.__backtest_window
        self.current_index = self.__backtest_window - 1
        # the reason we used double [] in iloc is because we want the output to be a dataframe as well
        self.__current_period = input_data.iloc[[self.current_index]]
        order_maker_data = input_data.iloc[0:self.current_index + 1]
        orders_temp = self.order_maker(order_maker_data, self.__current_period.iloc[0]["Close"])
        self.order_updater(orders_temp)
        beginning = self.current_index + 1
        for i in range(beginning, end):
            self.current_index = i + self.__backtest_window
            # by using double brackets we get a dataframe when we select a single row rather than a series
            self.__current_period = input_data.iloc[[self.current_index]]
            self.__next(input_data.iloc[i:self.current_index + 1])
        stats_dict = self.stats()
        return stats_dict
