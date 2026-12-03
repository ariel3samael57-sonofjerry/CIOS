import unittest
from krakenbot.api import Kraken
from krakenbot.order_book import OrderBook

class TestOrderBookReplay(unittest.TestCase):
    def setUp(self):
        self.kraken = Kraken({'key': 'fake_key', 'secret': 'fake_secret'})
        self.order_book = OrderBook(self.kraken)

    def test_replay_accuracy(self):
        # Mock the necessary methods to simulate an order book replay
        self.kraken.private.return_value = {
            'result': 'success',
            'order_book': {
                'asks': [['1.2345', '0.1'], ['1.2346', '0.2']],
                'bids': [['1.2344', '0.3'], ['1.2343', '0.4']]
            }
        }

        # Replay the order book
        self.order_book.replay()

        # Check if the order book was updated correctly
        self.assertEqual(self.order_book.asks, [['1.2345', '0.1'], ['1.2346', '0.2']])
        self.assertEqual(self.order_book.bids, [['1.2344', '0.3'], ['1.2343', '0.4']])

if __name__ == '__main__':
    unittest.main()
