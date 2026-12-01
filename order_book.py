"""
Order Matching Engine - a limit order book like the ones exchanges use.

Matching rule: price-time priority.
  - Best price trades first (highest bid, lowest ask).
  - At the same price, the order that arrived first trades first.

Data structures:
  - Two binary heaps (heapq) hold resting orders:
      bids: max-heap by price  -> stored as (-price, seq, order_id)
      asks: min-heap by price  -> stored as ( price, seq, order_id)
    Getting the best price is O(1); adding/removing an order is O(log n).
  - A dictionary (hash map) maps order_id -> Order for O(1) lookup and cancel.
  - Cancelled orders are removed lazily: marked inactive and skipped when they
    reach the top of the heap, which avoids an O(n) search through the heap.
"""

import heapq
import itertools
from dataclasses import dataclass

BUY, SELL = "buy", "sell"


@dataclass
class Order:
    order_id: int
    side: str
    price: float          # None for market orders
    qty: float
    seq: int              # arrival order, used for time priority
    active: bool = True


@dataclass
class Trade:
    buy_id: int
    sell_id: int
    price: float
    qty: float


class OrderBook:
    def __init__(self, symbol="XAUUSD"):
        self.symbol = symbol
        self.bids = []                    # max-heap via negative price
        self.asks = []                    # min-heap
        self.orders = {}                  # order_id -> Order
        self.trades = []                  # full trade history
        self._ids = itertools.count(1)
        self._seq = itertools.count()

    # ---------- public API ----------

    def limit(self, side, price, qty):
        """Place a limit order. Returns (order_id, trades). Unfilled quantity rests in the book."""
        self._validate(side, qty)
        if price <= 0:
            raise ValueError("price must be positive")
        order = Order(next(self._ids), side, price, qty, next(self._seq))
        trades = self._match(order)
        if order.qty > 0:
            self.orders[order.order_id] = order
            if side == BUY:
                heapq.heappush(self.bids, (-price, order.seq, order.order_id))
            else:
                heapq.heappush(self.asks, (price, order.seq, order.order_id))
        return order.order_id, trades

    def market(self, side, qty):
        """Place a market order: fills immediately at the best prices. Any unfilled part is dropped."""
        self._validate(side, qty)
        order = Order(next(self._ids), side, None, qty, next(self._seq))
        return order.order_id, self._match(order)

    def cancel(self, order_id):
        """Cancel a resting order. Returns True if it was cancelled."""
        order = self.orders.pop(order_id, None)
        if order is None or not order.active:
            return False
        order.active = False          # lazy deletion: heap entry is skipped later
        return True

    def best_bid(self):
        self._clean(self.bids)
        return -self.bids[0][0] if self.bids else None

    def best_ask(self):
        self._clean(self.asks)
        return self.asks[0][0] if self.asks else None

    def spread(self):
        bid, ask = self.best_bid(), self.best_ask()
        return round(ask - bid, 10) if bid is not None and ask is not None else None

    def depth(self, levels=5):
        """Total quantity at each price level: {'bids': [(price, qty)], 'asks': [...]}"""
        def aggregate(heap, sign):
            totals = {}
            for key, _, oid in heap:
                order = self.orders.get(oid)
                if order and order.active:
                    price = key * sign
                    totals[price] = totals.get(price, 0) + order.qty
            ordered = sorted(totals.items(), reverse=(sign == -1))
            return ordered[:levels]
        return {"bids": aggregate(self.bids, -1), "asks": aggregate(self.asks, 1)}

    # ---------- matching ----------

    def _match(self, incoming):
        trades = []
        book = self.asks if incoming.side == BUY else self.bids

        while incoming.qty > 0:
            self._clean(book)
            if not book:
                break
            key, _, resting_id = book[0]
            resting = self.orders[resting_id]
            best_price = key if incoming.side == BUY else -key

            # Limit orders only trade if the price crosses
            if incoming.price is not None:
                if incoming.side == BUY and best_price > incoming.price:
                    break
                if incoming.side == SELL and best_price < incoming.price:
                    break

            fill = min(incoming.qty, resting.qty)
            buy_id, sell_id = (incoming.order_id, resting.order_id) if incoming.side == BUY \
                else (resting.order_id, incoming.order_id)
            trade = Trade(buy_id, sell_id, best_price, fill)   # trades at the resting order's price
            trades.append(trade)
            self.trades.append(trade)

            incoming.qty -= fill
            resting.qty -= fill
            if resting.qty == 0:
                resting.active = False
                heapq.heappop(book)
                del self.orders[resting_id]

        return trades

    # ---------- helpers ----------

    def _clean(self, heap):
        """Pop cancelled or filled orders sitting at the top of a heap."""
        while heap:
            order = self.orders.get(heap[0][2])
            if order and order.active:
                return
            heapq.heappop(heap)

    @staticmethod
    def _validate(side, qty):
        if side not in (BUY, SELL):
            raise ValueError("side must be 'buy' or 'sell'")
        if qty <= 0:
            raise ValueError("quantity must be positive")
