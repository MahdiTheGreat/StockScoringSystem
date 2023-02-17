from backtesting import Backtest
from backtesting import Strategy
import pandas as pd

class Strat(Strategy):

    window=30

    def init(self):
        pass

    # Step through bars one by one
    def next(self):
        price = self.data.Close[-1]
        row_size=len(self.data.df)
        if row_size>=window:
            pricedata = self.data.df.iloc[row_size-window:row_size]

        if self.position:
            pass
        else:
            # Look at _Broker class for details on order processing
            # What happens when we have sl and tp, etc.
            self.buy(size=1, sl=price - 5, tp=price + 10)

# might want trade_on_close = True to deal with gapping for sl and tp
pricedata = pd.read_csv('pricedata.csv', parse_dates=True, index_col=0)
window = 30
bt = Backtest(pricedata, Strat, cash=10_000)
stats = bt.run(window= window)
bt.plot()
