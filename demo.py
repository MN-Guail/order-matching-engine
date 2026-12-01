"""Walk through the order book step by step: python demo.py"""

from order_book import OrderBook, BUY, SELL


def show(book, title):
    d = book.depth()
    print(f"\n--- {title} ---")
    print(f"{'BIDS (buy)':>22}   |   {'ASKS (sell)':<22}")
    for i in range(max(len(d['bids']), len(d['asks']))):
        b = f"{d['bids'][i][1]:>6} @ {d['bids'][i][0]:<9}" if i < len(d['bids']) else ""
        a = f"{d['asks'][i][0]:>9} x {d['asks'][i][1]:<6}" if i < len(d['asks']) else ""
        print(f"{b:>22}   |   {a:<22}")
    print(f"best bid {book.best_bid()}  best ask {book.best_ask()}  spread {book.spread()}")


def show_trades(trades):
    for t in trades:
        print(f"  TRADE {t.qty} @ {t.price}  (buy #{t.buy_id} / sell #{t.sell_id})")
    if not trades:
        print("  no trades, order rests in the book")


book = OrderBook("XAUUSD")

# Build a book of resting orders
for side, price, qty in [(BUY, 2649.5, 3), (BUY, 2649.0, 5), (BUY, 2648.5, 2),
                         (SELL, 2650.5, 4), (SELL, 2651.0, 6), (SELL, 2650.5, 1)]:
    book.limit(side, price, qty)
show(book, "Starting order book")

print("\n> Market BUY 6: sweeps the cheapest asks first (time priority at 2650.5)")
_, trades = book.market(BUY, 6)
show_trades(trades)
show(book, "After market buy")

print("\n> Limit SELL 4 @ 2649.0: crosses the bids, fills 3 @ 2649.5 then 1 @ 2649.0")
_, trades = book.limit(SELL, 2649.0, 4)
show_trades(trades)

print("\n> Limit BUY 2 @ 2648.0: below the best ask, so it waits")
order_id, trades = book.limit(BUY, 2648.0, 2)
show_trades(trades)
show(book, "Book now")

print(f"\n> Cancel order #{order_id}: {book.cancel(order_id)}")
show(book, "After cancel")
