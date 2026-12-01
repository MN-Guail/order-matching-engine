import unittest

from order_book import OrderBook, BUY, SELL


class TestOrderBook(unittest.TestCase):
    def setUp(self):
        self.book = OrderBook()

    def test_resting_orders_no_trade(self):
        self.book.limit(BUY, 100, 5)
        self.book.limit(SELL, 101, 5)
        self.assertEqual(self.book.best_bid(), 100)
        self.assertEqual(self.book.best_ask(), 101)
        self.assertEqual(self.book.spread(), 1)
        self.assertEqual(self.book.trades, [])

    def test_crossing_limit_trades_at_resting_price(self):
        self.book.limit(SELL, 101, 5)
        _, trades = self.book.limit(BUY, 102, 3)
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades[0].price, 101)
        self.assertEqual(trades[0].qty, 3)
        self.assertEqual(self.book.depth()["asks"], [(101, 2)])

    def test_price_priority(self):
        self.book.limit(SELL, 103, 1)
        self.book.limit(SELL, 101, 1)
        self.book.limit(SELL, 102, 1)
        _, trades = self.book.market(BUY, 3)
        self.assertEqual([t.price for t in trades], [101, 102, 103])

    def test_time_priority_same_price(self):
        first, _ = self.book.limit(BUY, 100, 2)
        second, _ = self.book.limit(BUY, 100, 2)
        _, trades = self.book.market(SELL, 3)
        self.assertEqual(trades[0].buy_id, first)
        self.assertEqual(trades[0].qty, 2)
        self.assertEqual(trades[1].buy_id, second)
        self.assertEqual(trades[1].qty, 1)

    def test_partial_fill_rests_remainder(self):
        self.book.limit(SELL, 101, 2)
        oid, trades = self.book.limit(BUY, 101, 5)
        self.assertEqual(sum(t.qty for t in trades), 2)
        self.assertEqual(self.book.best_bid(), 101)
        self.assertEqual(self.book.depth()["bids"], [(101, 3)])
        self.assertIn(oid, self.book.orders)

    def test_limit_does_not_trade_through_price(self):
        self.book.limit(SELL, 105, 5)
        _, trades = self.book.limit(BUY, 104, 5)
        self.assertEqual(trades, [])

    def test_market_order_on_empty_book(self):
        _, trades = self.book.market(BUY, 5)
        self.assertEqual(trades, [])

    def test_cancel(self):
        oid, _ = self.book.limit(BUY, 100, 5)
        self.book.limit(BUY, 99, 5)
        self.assertTrue(self.book.cancel(oid))
        self.assertFalse(self.book.cancel(oid))          # already gone
        self.assertEqual(self.book.best_bid(), 99)       # cancelled order skipped
        _, trades = self.book.market(SELL, 1)
        self.assertEqual(trades[0].price, 99)

    def test_depth_aggregates_levels(self):
        self.book.limit(BUY, 100, 2)
        self.book.limit(BUY, 100, 3)
        self.book.limit(BUY, 99, 1)
        self.assertEqual(self.book.depth()["bids"], [(100, 5), (99, 1)])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            self.book.limit("hold", 100, 1)
        with self.assertRaises(ValueError):
            self.book.limit(BUY, 100, 0)
        with self.assertRaises(ValueError):
            self.book.limit(BUY, -5, 1)


if __name__ == "__main__":
    unittest.main()
