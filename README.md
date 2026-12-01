# ⚙️ Order Matching Engine (Python + Data Structures)

A simplified version of the engine an exchange uses to match buyers and sellers. It keeps a **limit order book**, matches orders using **price-time priority**, and supports limit orders, market orders, partial fills and cancellations.

I built it to understand what happens behind the "Buy" and "Sell" buttons I use when trading gold and indices, and to practise data structures in a real use case.

## Data structures used
| Structure | Used for | Cost |
|---|---|---|
| **Binary heap** (`heapq`), max-heap for bids | Find the highest buy price | O(1) peek, O(log n) insert/remove |
| **Binary heap**, min-heap for asks | Find the lowest sell price | O(1) peek, O(log n) insert/remove |
| **Hash map** (`dict`) | Look up any order by ID, cancel it | O(1) |
| **Lazy deletion** | Cancel without searching the heap | Avoids an O(n) scan |

Python's `heapq` is a min-heap, so bids are stored with a **negative price** to make the highest price come out first. Each entry also stores an arrival number, so at the same price the earlier order wins (time priority).

## Features
- Limit orders: trade if the price crosses, otherwise rest in the book
- Market orders: fill immediately against the best prices
- Partial fills: unfilled quantity stays in the book
- Cancel any resting order by ID
- Best bid, best ask, spread, and market depth by price level
- 10 unit tests

## Run it
Needs Python 3.8+ only. No extra packages.

```bash
python demo.py                 # step-by-step walkthrough
python -m unittest -v          # run the tests
```

## Demo output
```
--- Starting order book ---
            BIDS (buy)   |   ASKS (sell)
         3 @ 2649.5      |      2650.5 x 5
         5 @ 2649.0      |      2651.0 x 6
         2 @ 2648.5      |
best bid 2649.5  best ask 2650.5  spread 1.0

> Market BUY 6: sweeps the cheapest asks first (time priority at 2650.5)
  TRADE 4 @ 2650.5  (buy #7 / sell #4)
  TRADE 1 @ 2650.5  (buy #7 / sell #6)
  TRADE 1 @ 2651.0  (buy #7 / sell #5)
```

## Use it in code
```python
from order_book import OrderBook, BUY, SELL

book = OrderBook("XAUUSD")
book.limit(SELL, 2650.5, 4)
order_id, trades = book.limit(BUY, 2651.0, 2)   # crosses: trades 2 @ 2650.5
print(book.best_ask(), book.depth())
```

## Project structure
```
order_book.py        the engine (OrderBook, Order, Trade)
demo.py              printed walkthrough
test_order_book.py   unit tests
```

---
Made by Mohammed Guail
