import random
import unittest

from market import a_serves, execute, price_model, simulate


class TestMarket(unittest.TestCase):
    def test_service_order(self):
        self.assertEqual([a_serves(i) for i in range(7)],
                         [True, False, False, True, True, False, False])

    def test_prices(self):
        price = price_model(.5, .5)
        self.assertEqual(price(0, 0), .5)
        self.assertEqual(price(7, 6), .75)
        self.assertEqual(price(8, 6), 1)
        self.assertEqual(price(6, 8), 0)
        self.assertAlmostEqual(price_model(.65, .60)(6, 6), .26 / .47)

    def test_settlement_and_control(self):
        price = price_model(.5, .5)
        for a_wins in (True, False):
            path = [(i, 0) if a_wins else (0, i) for i in range(8)]
            self.assertEqual(execute(path, price, price, 0, .01, .005), (0, False))
            profit, filled = execute(path, price, price, 1, .01, .005)
            self.assertTrue(filled)
            self.assertAlmostEqual(profit, .485)

    def test_simulation_matches_exact_price(self):
        rng = random.Random(42)
        outcomes = [simulate(rng, .65, .60)[-1] for _ in range(10000)]
        observed = sum(a > b for a, b in outcomes) / len(outcomes)
        self.assertLess(abs(observed - price_model(.65, .60)(0, 0)), .02)


if __name__ == '__main__':
    unittest.main()
