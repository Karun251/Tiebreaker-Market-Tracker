# Tiebreaker-Market-Tracker
Looking into tiebreaks a bit deeper, specifically based on betting app predictions and chances. Try to predict my own chance of winning when I'm playing in a Tiebreak

How much is one point worth? In this model, a $1 contract on player A starts at 58.2¢. Winning the first point moves its fair price to 66.3¢. Losing it drops the price to 43.1¢. A serves first and wins 65% of service points, so losing that point is the bigger surprise.

This Python experiment prices every score in a first-to-seven, win-by-two tiebreak, then asks whether a trader can cover the spread and fee when a simulated venue updates its quotes a point late.

## Reproduce the experiment

From this folder, run with Python 3.8 or later. It uses the standard library.

```sh
python market.py
python market.py --assume-a .75
python market.py --matches 10000 --seed 42 --csv outcomes.csv
python -m unittest -v
```

## What happens in 5,000 simulated tiebreaks?

Default seed 17. Each row uses the same matches and charges half a cent per purchase. Mean profit includes matches with no trade.

| Quote delay | Half-spread | Trades | Mean profit per match |
|---|---:|---:|---:|
| Current score | 2¢ | 0 | 0.00¢ |
| One point | 2¢ | 5,000 | +6.65¢ |
| One point | 6¢ | 5,000 | +2.65¢ |
| One point | 10¢ | 5,000 | +3.29¢ |

Why does the last row improve? Raising the spread changes which trade gets made. After A wins the opening point, an 8.1¢ price move clears a 6.5¢ total cost but falls short of 10.5¢. The trader waits and can enter on a different point or side. Each row therefore represents its own entry rule.

## Where the price comes from

A serves once, B twice, A twice, and service continues in pairs. At each score, the contract value is the weighted average of its values after winning and losing the next point. The weights depend on who serves. A win pays $1 and a loss pays $0.

At 6–6 or any later tie, the next two points include one serve from each player. A wins both with probability 0.65 × 0.40 = 0.26 and loses both with probability 0.35 × 0.60 = 0.21. Splitting the points returns the players to a tie. A's chance of eventually winning is therefore 0.26 / (0.26 + 0.21), or 55.3%.

## How the trade works

The trader sees the current score and buys the first A or B contract whose estimated value exceeds the quoted ask plus the fee. The venue sets each ask to its midpoint plus the half-spread, capped at $1. Each match allows one unit total, held to settlement. Trading decisions use only prices available at entry. The simulated final score determines the payout.

The stale-quote advantage is built into the experiment. It assumes immediate fills, fixed independent point probabilities and a guaranteed delay. The outputs describe synthetic matches. There is no historical price feed, queue, competing trader or measured live return.

## An experiment to try

Run the second command above. The trader now thinks A wins 75% of service points while A actually wins 65%. Against current quotes at a 2¢ half-spread, this trader buys immediately and loses 1.98¢ per match on average in the sample. Try 67%, 70% and 72% across several seeds. At what estimate does the trader begin buying before the first point? Compare that threshold with the starting price and transaction cost.
