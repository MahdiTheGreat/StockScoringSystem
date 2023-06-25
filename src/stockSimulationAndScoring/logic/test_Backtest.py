
from Backtest import *
from dataclasses import dataclass
from pandas import DataFrame,DatetimeIndex,read_csv
from numpy import sum

# price_data = {"Open": [2, 4, 7, 10], "Close": [3, 5, 8, 11], "Low": [1, 3, 6, 9], "High": [4, 6, 9, 12]}
# df = {'Date': ["2007-07-01", "2007-07-02", "2007-07-03", "2007-07-04"], **price_data}
price_data = {"Open": [2, 4, 7], "Close": [3, 5, 8], "Low": [1, 3, 6], "High": [4, 6, 9]}
df = {'Date': ["2007-07-01", "2007-07-02", "2007-07-03"], **price_data}
df_rising = DataFrame(df)
df_rising.index = DatetimeIndex(df['Date'])
precision=4
# plot(df_rising, type='candle')

for value in price_data.values(): value.reverse()
df_falling = DataFrame(df)
df_falling.index = DatetimeIndex(df['Date'])
scoringSystem=ScoringSystem(precision=precision)

# plot(df_falling, type='candle')

def test_scale():
    result = scale(0, -1, 1)
    assert result == 1 / 2


def test_find_nearest():
    result = find_nearest([1, 4, 5], 2)
    assert result == 1


def test_half_gaussian_membership():
    mean = 0.5
    result = half_gaussian_membership(value=[0, mean, 1], current_mean=mean, current_std=0.4, right_sided=True)
    assert len(result) == 3 and result[1] == 1


def test_crossed_sars_detector():
    sars = [3, 5, 6]
    open_price = 4
    close_price = 5.5
    result = scoringSystem.crossed_sars_detector(sars=sars, open_price=open_price, close_price=close_price)
    assert len(result) == 1


def test_get_change():
    result = get_change(1.5, 1)
    assert result == 0.5


def test_fuzzy_cross_output():
    mean,std, sensitivity, min_position = 0,0.02, 2, 0.01
    result1 = scoringSystem.fuzzy_cross_output(mean,std, sensitivity, 100)
    result2 = scoringSystem.fuzzy_cross_output(mean,std, sensitivity, -100)
    assert result1 == 1 and result2 == 0


def test_sar_finder():
    input_data = read_csv('test_pricedata.csv', parse_dates=True, index_col=0)
    window_size = 60
    window_of_data = input_data.iloc[0:window_size]
    sars, labels = scoringSystem.sar_finder(
        price_feature=window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist())

    strengths = sum(labels, axis=0).tolist()


    assert len(sars) >= 1
    assert len(sars) == len(strengths)


def test_sar_finder_score_calculator():
    input_data = read_csv('test_pricedata.csv', parse_dates=True, index_col=0)
    window_size = 60
    maximum = input_data.shape[0] - window_size
    values = []
    for i in range(0, maximum - 1):
        current_index = i + window_size
        window_of_data = input_data.iloc[i:current_index]
        sars, labels = scoringSystem.sar_finder(
            price_feature=window_of_data.loc[:, 'High'].tolist() + window_of_data.loc[:, 'Low'].tolist())
        sar_strength_dict = dict(zip(sars, sum(labels, axis=0).tolist()))
        value, nb, na = scoringSystem.score_calculator(window_of_data, sars, sar_strength_dict)
        values.append(value)

    assert sum(list(map(abs, values))) != 0


class TestBacktest(Backtest):
    # class methods should be separately tested as well however since the class methods here are private
    # and require the private attributes inside the class, that was not possible and creating mock methods
    # to test didn't make any sense

    def __init__(self, balance, commission, backtest_window, min_rrr, precision,premade_orders,assertions):
        self.premade_orders=premade_orders
        self.assertions=assertions
        self.premade_order_dropped=False
        super(TestBacktest, self).__init__(balance=balance, commission=commission, backtest_window=backtest_window,
                                              min_rrr=min_rrr,precision=precision)

    def orders_maker(self, window_of_data, close_price):
        if self.premade_order_dropped==False:
         self.premade_order_dropped=True
         return self.premade_orders
        else: return []

    def collect_data(self):
        self.assertions(self.current_index,self.get_orders(),self.get_filled_orders())

    def start(self, input_data):
        stats_dict = super(TestBacktest, self).start(input_data)
        return stats_dict


def order_assertions(i,orders,filled_orders):
    match i:
        case 0:
            pass
            assert len(filled_orders) == 1
            assert len(orders) == 1
        case 1:
            pass
            assert len(filled_orders) == 1
            assert len(orders) == 0
        case 2:
            pass
            assert len(filled_orders) == 0
            assert len(orders) == 0

def TestBacktest_falling():

    sl = df_falling.iloc[0]['Close'] - 0.001
    tp = df_falling.iloc[0]['Close'] + 0.001
    sl_pending = df_falling.iloc[1]['Open'] - 0.001
    tp_pending = df_falling.iloc[1]['Open'] + 0.001
    orders = [Order(size=0.1, sl=sl, tp=tp, long=True),
              Order(size=0.2, sl=sl_pending, tp=tp_pending, limit=df_falling.iloc[1]['Open']+0.1,
                    long=True, order_status=PendingOrderStatus.semi_pending)]

    initial_balance = 100
    TestBacktest=TestBacktest(balance=initial_balance,commission=0,backtest_window=1,min_rrr=1,precision=4,premade_orders=orders,assertions=order_assertions)
    stats=TestBacktest.start(df_falling)
    current_balance=TestBacktest.get_balance()

    assert initial_balance > current_balance
    assert stats['rate'] == 0
    assert stats['trades']==len(orders)

    orders = [Order(size=0.1, sl=tp, tp=sl, long=False),
              Order(size=0.2, sl=tp_pending, tp=sl_pending, limit=df_falling.iloc[1]['Open'] -0.1,
                    long=False, order_status=PendingOrderStatus.semi_pending)]
    TestBacktest=TestBacktest(balance=initial_balance,commission=0,backtest_window=1,min_rrr=1,precision=4,premade_orders=orders,assertions=order_assertions)
    stats = TestBacktest.start(df_falling)
    current_balance = TestBacktest.get_balance()
    pass
    assert initial_balance < current_balance
    assert stats['rate'] == 1
    assert stats['trades'] == len(orders)

def TestBacktest_rising():

    sl = df_rising.iloc[0]['Close'] - 0.001
    tp = df_rising.iloc[0]['Close'] + 0.001
    sl_pending = df_rising.iloc[1]['Open'] - 0.001
    tp_pending = df_rising.iloc[1]['Open'] + 0.001
    orders = [Order(size=0.1, sl=sl, tp=tp, long=True),
              Order(size=0.2, sl=sl_pending, tp=tp_pending, limit=df_rising.iloc[1]['Open']+0.1,
                    long=True, order_status=PendingOrderStatus.semi_pending)]

    initial_balance = 100
    TestBacktest=TestBacktest(balance=initial_balance,commission=0,backtest_window=1,min_rrr=1,precision=4,premade_orders=orders,assertions=order_assertions)
    stats=TestBacktest.start(df_rising)
    assert initial_balance < TestBacktest.get_balance()
    assert stats['rate'] == 1
    assert stats['trades']== len(orders)


    orders = [Order(size=0.1, sl=tp, tp=sl, long=False),
              Order(size=0.2, sl=tp_pending, tp=sl_pending, limit=df_rising.iloc[1]['Open'] - 0.1,
                    long=False, order_status=PendingOrderStatus.semi_pending)]
    TestBacktest=TestBacktest(balance=initial_balance,commission=0,backtest_window=1,min_rrr=1,precision=4,premade_orders=orders,assertions=order_assertions)
    stats = TestBacktest.start(df_rising)
    assert initial_balance > TestBacktest.get_balance()
    assert stats['rate'] == 0
    assert stats['trades'] == len(orders)











