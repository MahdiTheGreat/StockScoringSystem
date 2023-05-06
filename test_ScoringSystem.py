import Backtest
from Backtest import *
import pandas as pd
from dataclasses import dataclass
from ScoringSystem import*
from pandas import read_csv
from numpy import sum


# price_data = {"Open": [2, 4, 7, 10], "Close": [3, 5, 8, 11], "Low": [1, 3, 6, 9], "High": [4, 6, 9, 12]}
# df = {'Date': ["2007-07-01", "2007-07-02", "2007-07-03", "2007-07-04"], **price_data}
price_data = {"Open": [2, 4, 7], "Close": [3, 5, 8], "Low": [1, 3, 6], "High": [4, 6, 9]}
df = {'Date': ["2007-07-01", "2007-07-02", "2007-07-03"], **price_data}
df_rising = pd.DataFrame(df)
df_rising.index = pd.DatetimeIndex(df['Date'])
# plot(df_rising, type='candle')


for value in price_data.values(): value.reverse()
df_falling = pd.DataFrame(df)
df_falling.index = pd.DatetimeIndex(df['Date'])
# plot(df_falling, type='candle')

def order_assertions(i,orders,filled_orders):
    match i:
        case 0:
            assert len(filled_orders) == 1
            assert len(orders) == 1
        case 1:

            assert len(filled_orders) == 1
            assert len(orders) == 0
        case 2:

            assert len(filled_orders) == 0
            assert len(orders) == 0


@dataclass
class Balance:
    value: int

def orders_updater(order, balance, filled_orders, current_period):
    order_value = order.fill(balance.value, current_period)
    if order_value is None or order_value != 0:
        if order_value is not None:
            filled_orders.append(order)
            pass
            balance.value += -order_value
        return False
    else:
        return True

def filled_orders_updater(order, balance, current_period):
    order_balance, pl = order.order_check(current_period)
    if order_balance is not None:
        balance.value += order_balance
        return False
    else:
        return True

# def test_scale():
#     result = scale(0, -1, 1)
#     assert result == 1 / 2
#
#
# def test_find_nearest():
#     result = find_nearest([1, 4, 5], 2)
#     assert result == 1
#
#
# def test_half_gaussian_membership():
#     mean = 0.5
#     result = half_gaussian_membership(value=[0, mean, 1], current_mean=mean, current_std=0.4, right_sided=True)
#     assert len(result) == 3 and result[1] == 1
#
#
# def test_crossed_sars_detector():
#     sars = [3, 5, 6]
#     open_price = 4
#     close_price = 5.5
#     result = crossed_sars_detector(sars=sars, open_price=open_price, close_price=close_price)
#     assert len(result) == 1
#
#
# def test_get_change():
#     result = get_change(1.5, 1)
#     assert result == 0.5
#
#
# def test_fuzzy_cross_output():
#     mean,std, sensitivity, min_position = 0,0.02, 2, 0.01
#     result1 = fuzzy_cross_output(mean,std, sensitivity, min_position, 100)
#     result2 = fuzzy_cross_output(mean,std, sensitivity, min_position, -100)
#     assert result1 == 1 and result2 == 0
#
#
# def test_sar_finder():
#     input_data = read_csv('price_data.csv', parse_dates=True, index_col=0)
#
#     window_size = 60
#     window_of_data = input_data.iloc[0:window_size]
#     sars, labels = sar_finder(
#         price_feature=window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist())
#
#     strengths = sum(labels, axis=0).tolist()
#
#     assert len(sars) >= 1
#     assert len(sars) == len(strengths)
#
#
# def test_sar_finder_indicator_value():
#     input_data = read_csv('price_data.csv', parse_dates=True, index_col=0)
#     window_size = 60
#     maximum = input_data.shape[0] - window_size
#     values = []
#     for i in range(0, maximum - 1):
#         current_index = i + window_size
#         window_of_data = input_data.iloc[i:current_index]
#         sars, labels = sar_finder(
#             price_feature=window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist())
#         sar_strength_dict = dict(zip(sars, sum(labels, axis=0).tolist()))
#         value, nb, na = indicator_value(window_of_data, sars, sar_strength_dict, min_position=0.01)
#         values.append(value)
#
#     assert sum(list(map(abs, values))) != 0
#
#
# class Test_backtest(Backtest.Backtest):
#
#     def __init__(self, balance, commission, backtest_window, min_rrr, min_position,premade_orders,assertions):
#         self.premade_orders=premade_orders
#         self.assertions=assertions
#         self.premade_order_dropped=False
#         super(Test_backtest, self).__init__(balance=balance, commission=commission, backtest_window=backtest_window,
#                                               min_rrr=min_rrr, min_position=min_position)
#
#     def order_maker(self, window_of_data, close_price):
#         if self.premade_order_dropped==False:
#          self.premade_order_dropped=True
#          return self.premade_orders
#
#     def collect_data(self):
#         self.assertions(self.current_index,self.get_orders(),self.get_filled_orders())
#
#     def start(self, input_data):
#         stats_dict = super(Test_backtest, self).start(input_data)
#         return stats_dict


def test_order_falling():
    sl = df_falling.iloc[0]['Close'] - 0.001
    tp = df_falling.iloc[0]['Close'] + 0.001
    sl_pending = df_falling.iloc[1]['Open'] - 0.001
    tp_pending = df_falling.iloc[1]['Open'] + 0.001
    orders = [Order(size=0.1, sl=sl, tp=tp, long=True),
              Order(size=0.2, sl=sl_pending, tp=tp_pending, limit=df_falling.iloc[1]['Open']+0.1,
                    long=True, pending_status=Order_status.semi_pending)]
    filled_orders = []
    initial_balance = 100
    balance = Balance(initial_balance)

    for i in range(df_falling.shape[0]):
        current_period = df_falling.iloc[[i]]
        perv_price = df_falling.iloc[df_falling.shape[0] - 2]['Close'] if i != 0 else None
        # first we update stop losses of orders
        if perv_price is not None: map(lambda x: x.update_sl(perv_price), filled_orders)
        # then we manage the orders which have been filled and see if their stop losses or take profits have been
        # reached.
        filled_orders = [filled_order for filled_order in filled_orders
                               if filled_orders_updater(filled_order,balance,current_period)]
        orders = [order for order in orders if orders_updater(order,balance,filled_orders,current_period)]
        order_assertions(i,orders,filled_orders)

    assert initial_balance > balance.value

    balance = Balance(initial_balance)
    orders = [Order(size=0.1, sl=tp, tp=sl, long=False),
              Order(size=0.2, sl=tp_pending, tp=sl_pending, limit=df_falling.iloc[1]['Open'] - 0.1,
                    long=False, pending_status=Order_status.semi_pending)]
    filled_orders = []


    for i in range(df_falling.shape[0]):
        current_period = df_falling.iloc[[i]]
        perv_price = df_falling.iloc[df_falling.shape[0] - 2]['Close'] if i != 0 else None
        # first we update stop losses of orders
        if perv_price is not None: map(lambda x: x.update_sl(perv_price), filled_orders)
        # then we manage the orders which have been filled and see if their stop losses or take profits have been
        # reached.
        filled_orders = [filled_order for filled_order in filled_orders
                         if filled_orders_updater(filled_order, balance, current_period)]
        orders = [order for order in orders if orders_updater(order, balance, filled_orders, current_period)]
        order_assertions(i,orders,filled_orders)

    assert initial_balance < balance.value


def test_order_rising():

    sl = df_rising.iloc[0]['Close'] - 0.001
    tp = df_rising.iloc[0]['Close'] + 0.001
    sl_pending = df_rising.iloc[1]['Open'] - 0.001
    tp_pending = df_rising.iloc[1]['Open'] + 0.001
    orders = [Order(size=0.1, sl=sl, tp=tp, long=True),
              Order(size=0.2, sl=sl_pending, tp=tp_pending, limit=df_rising.iloc[1]['Open'] + 0.1,
                    long=True, pending_status=Order_status.semi_pending)]
    filled_orders = []
    initial_balance = 100
    balance = Balance(initial_balance)

    for i in range(df_rising.shape[0]):
        current_period = df_rising.iloc[[i]]
        perv_price = df_rising.iloc[df_rising.shape[0] - 2]['Close'] if i != 0 else None
        # first we update stop losses of orders
        if perv_price is not None: map(lambda x: x.update_sl(perv_price), filled_orders)
        # then we manage the orders which have been filled and see if their stop losses or take profits have been
        # reached.
        filled_orders = [filled_order for filled_order in filled_orders
                         if filled_orders_updater(filled_order, balance, current_period)]
        orders = [order for order in orders if orders_updater(order, balance, filled_orders, current_period)]
        order_assertions(i, orders, filled_orders)

    assert initial_balance < balance.value


    orders = [Order(size=0.1, sl=tp, tp=sl, long=False),
              Order(size=0.2, sl=tp_pending, tp=sl_pending, limit=df_rising.iloc[1]['Open'] - 0.1,
                    long=False, pending_status=Order_status.semi_pending)]
    filled_orders = []
    initial_balance = 100
    balance = Balance(initial_balance)

    for i in range(df_rising.shape[0]):
        current_period = df_rising.iloc[[i]]
        perv_price = df_rising.iloc[df_rising.shape[0] - 2]['Close'] if i != 0 else None
        # first we update stop losses of orders
        if perv_price is not None: map(lambda x: x.update_sl(perv_price), filled_orders)
        # then we manage the orders which have been filled and see if their stop losses or take profits have been
        # reached.
        filled_orders = [filled_order for filled_order in filled_orders
                         if filled_orders_updater(filled_order, balance, current_period)]
        orders = [order for order in orders if orders_updater(order, balance, filled_orders, current_period)]
        order_assertions(i, orders, filled_orders)

    assert initial_balance > balance.value


def test_backtest_falling():

    sl = df_falling.iloc[0]['Close'] - 0.001
    tp = df_falling.iloc[0]['Close'] + 0.001
    sl_pending = df_falling.iloc[1]['Open'] - 0.001
    tp_pending = df_falling.iloc[1]['Open'] + 0.001
    orders = [Order(size=0.1, sl=sl, tp=tp, long=True),
              Order(size=0.2, sl=sl_pending, tp=tp_pending, limit=df_falling.iloc[1]['Open']+0.1,
                    long=True, pending_status=Order_status.semi_pending)]

    initial_balance = 100
    test_backtest=Test_backtest(initial_balance,0,1,1,0.0000001,orders,order_assertions)
    stats=test_backtest.start(df_falling)
    assert initial_balance > test_backtest.get_balance()

    assert stats['rate'] == 0
    assert stats['trades']==len(orders)


    orders = [Order(size=0.1, sl=tp, tp=sl, long=False),
              Order(size=0.2, sl=tp_pending, tp=sl_pending, limit=df_falling.iloc[1]['Open'] -0.1,
                    long=False, pending_status=Order_status.semi_pending)]
    test_backtest = Test_backtest(initial_balance, 0, 1, 1, 0.0000001, orders, order_assertions)
    stats = test_backtest.start(df_falling)
    assert initial_balance < test_backtest.get_balance()

    assert stats['rate'] == 1
    assert stats['trades'] == len(orders)

def test_backtest_rising():

    sl = df_rising.iloc[0]['Close'] - 0.001
    tp = df_rising.iloc[0]['Close'] + 0.001
    sl_pending = df_rising.iloc[1]['Open'] - 0.001
    tp_pending = df_rising.iloc[1]['Open'] + 0.001
    orders = [Order(size=0.1, sl=sl, tp=tp, long=True),
              Order(size=0.2, sl=sl_pending, tp=tp_pending, limit=df_rising.iloc[1]['Open']+0.1,
                    long=True, pending_status=Order_status.semi_pending)]

    initial_balance = 100
    test_backtest=Test_backtest(initial_balance,0,1,1,0.0000001,orders,order_assertions)
    stats=test_backtest.start(df_rising)
    assert initial_balance < test_backtest.get_balance()
    assert stats['rate'] == 1
    assert stats['trades']== len(orders)


    orders = [Order(size=0.1, sl=tp, tp=sl, long=False),
              Order(size=0.2, sl=tp_pending, tp=sl_pending, limit=df_rising.iloc[1]['Open'] - 0.1,
                    long=False, pending_status=Order_status.semi_pending)]
    test_backtest = Test_backtest(initial_balance, 0, 1, 1, 0.0000001, orders, order_assertions)
    stats = test_backtest.start(df_rising)
    assert initial_balance > test_backtest.get_balance()
    assert stats['rate'] == 0
    assert stats['trades'] == len(orders)











