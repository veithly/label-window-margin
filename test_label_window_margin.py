from itertools import product
from random import Random
from unittest import TestCase

from label_window_margin import Margin, weakest_window


def brute(events, lo, hi, width, prices):
    candidates = []
    for start in range(lo, hi-width+2):
        labels = sorted({tag for x, tag in events if start <= x < start+width})
        candidates.append((sum(prices.get(tag, 1) for tag in labels), start, tuple(labels)))
    return Margin(*min(candidates))


class WindowTest(TestCase):
    def test_sparse_huge(self):
        upper = 10**120
        self.assertEqual(weakest_window([(0, 7), (upper, 8)], 0, upper, upper-1),
                         Margin(0, 1, ()))

    def test_empty(self):
        self.assertEqual(weakest_window([], -5, 8, 1), Margin(0, -5, ()))
        self.assertEqual(weakest_window([(3, 4)], -2, 1, 4), Margin(0, -2, ()))

    def test_tied_events_repeated_labels(self):
        events = [(0, 4), (0, 4), (1, 7), (2, 4)]
        self.assertEqual(weakest_window(iter(events), 0, 2, 2, {4: 5}),
                         Margin(6, 0, (4, 7)))

    def test_prices(self):
        events = [(0, 0), (1, 1), (1, 2)]
        self.assertEqual(weakest_window(events, 0, 1, 1, {0: 7}), Margin(2, 1, (1, 2)))

    def test_errors(self):
        for args in [(0, 1, 0), (1, 0, 1), (2, 4, 4)]:
            with self.assertRaises(ValueError):
                weakest_window([], *args)
        with self.assertRaises(ValueError):
            weakest_window([], 1, 1, 1, {2: 0})
        for args in [([(0, 3.4)], 0, 1, 1), ([], 0, True, 1), ([], 0, 1, 1, {1: "7"})]:
            with self.assertRaises(TypeError):
                weakest_window(*args)

    def test_exhaustive(self):
        for row in product([None, 1, 2], repeat=6):
            events = [(i, label) for i, label in enumerate(row) if label is not None]
            for width in range(1, 7):
                prices = {1: 5}
                self.assertEqual(weakest_window(events, 0, 5, width, prices),
                                 brute(events, 0, 5, width, prices))

    def test_random(self):
        r = Random(428)
        for _ in range(4000):
            events = [(r.randrange(-12, 20), r.randrange(-3, 6))
                      for _ in range(r.randrange(40))]
            width = r.randrange(1, 20)
            prices = {i: r.randrange(1, 8) for i in range(5)}
            self.assertEqual(weakest_window(events, -6, 12, width, prices),
                             brute(events, -6, 12, width, prices))
