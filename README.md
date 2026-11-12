# Tiebreaker-Market-Tracker
A tennis question with a trading angle: how much should my chance of winning change after one point? This project prices a tiebreak from the score and each player's service-point win rate, then tests decisions against a simulated market.

[Open the interactive notebook in Google Colab](https://colab.research.google.com/github/Karun251/Tiebreaker-Market-Tracker/blob/main/courtside.ipynb) and run the cells in order to try your own serve estimates.

![Probability of player A winning at every score from 0–0 to 6–6. At 0–0 the chance is 58%, at 1–0 it is 66%, and at 0–1 it is 43%.](score-map.svg)

How much is one point worth? In this model, a $1 contract on player A starts at 58.2¢. Winning the first point moves its fair price to 66.3¢. Losing it drops the price to 43.1¢. A serves first and wins 65% of service points, so losing that point is the bigger surprise.

This Python experiment prices every score in a first-to-seven, win-by-two tiebreak, then asks whether a trader can cover the spread and fee when a simulated venue updates its quotes a point late.

## How wrong does a serve estimate have to be before I trade?

Both sides see the opening score. The venue knows A wins 65% of service points and B wins 60%. Only the trader's estimate of A changes. These are exact model expectations for the opening decision.

| Trader's estimate of A on serve | Trader's chance of A winning the tiebreak | Opening decision | Expected profit |
|---|---:|---|---:|
| 63% | 54.9% | Buy B | −2.5¢ |
| 65% | 58.2% | Pass | 0¢ |
| 67% | 61.4% | Buy A | −2.5¢ |

A two-percentage-point error in either direction is enough to trigger a trade in this example. Since the venue has the correct inputs, the purchase loses the 2¢ half-spread and 0.5¢ fee in expectation. An individual trade can still win. Compare this with the delayed-quote experiment below, where the trader sees a point before the venue updates.

## Reproduce the experiment

From this folder, run with Python 3.8 or later. The simulator and tests use the standard library. To regenerate the figure and opening-trade study locally, install Matplotlib 3.6 or later and run `python score_study.py`.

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

