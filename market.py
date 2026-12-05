"""Exact pricing and a reproducible synthetic market for a tennis tiebreak."""
import argparse
import csv
import random
from functools import lru_cache
from statistics import mean


def a_serves(points_played):
    """A serves first. B serves the next two points, then A the next two."""
    return points_played % 4 in (0, 3)


def price_model(a_serve, b_serve):
    """Return the probability A wins from each score, given serve win rates."""
    if not all(0 < rate < 1 for rate in (a_serve, b_serve)):
        raise ValueError("Serve probabilities must be strictly between 0 and 1.")
    win_both = a_serve * (1 - b_serve)
    lose_both = (1 - a_serve) * b_serve
    tied_extension = win_both / (win_both + lose_both)

    @lru_cache(None)
    def price(a, b):
        if max(a, b) >= 7 and abs(a - b) >= 2:
            return float(a > b)
        if min(a, b) >= 6 and a == b:
            return tied_extension
        point = a_serve if a_serves(a + b) else 1 - b_serve
        return point * price(a + 1, b) + (1 - point) * price(a, b + 1)

    return price


def simulate(rng, a_serve, b_serve):
    scores = [(0, 0)]
    a = b = 0
    while max(a, b) < 7 or abs(a - b) < 2:
        chance = a_serve if a_serves(a + b) else 1 - b_serve
        if rng.random() < chance:
            a += 1
        else:
            b += 1
        scores.append((a, b))
    return scores


def execute(scores, trader, venue, lag, half_spread, fee):
    """Buy at most one A or B contract per match and hold to settlement."""
    for i, score in enumerate(scores[:-1]):
        fair = trader(*score)
        quote = venue(*scores[max(0, i - lag)])
        for side, probability, midpoint in [('A', fair, quote), ('B', 1-fair, 1-quote)]:
            cost = min(1.0, midpoint + half_spread) + fee
            if probability > cost + 1e-12:
                a_wins = scores[-1][0] > scores[-1][1]
                return int(a_wins == (side == 'A')) - cost, True
    return 0.0, False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matches', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=17)
    parser.add_argument('--a-serve', type=float, default=.65)
    parser.add_argument('--b-serve', type=float, default=.60)
    parser.add_argument('--assume-a', type=float, help='Trader estimate for A on serve')
    parser.add_argument('--csv', help='Optional match-level output file')
    args = parser.parse_args()
    if args.matches < 1:
        parser.error('--matches must be positive')
    try:
        venue = price_model(args.a_serve, args.b_serve)
        trader = price_model(args.a_serve if args.assume_a is None else args.assume_a, args.b_serve)
    except ValueError as error:
        parser.error(str(error))
    rng = random.Random(args.seed)
    paths = [simulate(rng, args.a_serve, args.b_serve) for _ in range(args.matches)]
    print(f"A win price at 0-0: {venue(0,0):.3f}; after 1-0: {venue(1,0):.3f}; after 0-1: {venue(0,1):.3f}")
    rows = []
    print('Quote lag | Half-spread | Trades | Mean P&L per match ($)')
    for lag, spread in [(0, .02), (1, .02), (1, .06), (1, .10)]:
        profits = []
        fills = 0
        for i, path in enumerate(paths):
            profit, filled = execute(path, trader, venue, lag, spread, .005)
            profits.append(profit)
            fills += filled
            if args.csv:
                rows.append((i+1, lag, spread, int(filled), profit))
        print(f'{lag:9} | {spread:11.2f} | {fills:6} | {mean(profits):+.4f}')
    if args.csv:
        with open(args.csv, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['match', 'lag_points', 'half_spread', 'filled', 'pnl_dollars'])
            writer.writerows(rows)


if __name__ == '__main__':
    main()
