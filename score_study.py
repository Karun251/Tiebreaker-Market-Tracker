"""Reproduce the README figure and opening-trade sensitivity study."""
from market import price_model


def opening_trade(estimate, actual=.65, opponent=.60, half_spread=.02, fee=.005):
    """Price one $1 contract before the first point under two serve estimates."""
    venue = price_model(actual, opponent)(0, 0)
    trader = price_model(estimate, opponent)(0, 0)
    for side, belief, fair in [('A', trader, venue), ('B', 1-trader, 1-venue)]:
        cost = min(1, fair + half_spread) + fee
        if belief > cost + 1e-12:
            return trader, side, fair - cost
    return trader, 'Pass', 0.0


def score_chart(a_serve=.65, b_serve=.60):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    price = price_model(a_serve, b_serve)
    values = [[price(a, b) for a in range(7)] for b in range(7)]
    colors = LinearSegmentedColormap.from_list('court', ['#934315', '#fff6df', '#07584c'])
    fig, ax = plt.subplots(figsize=(7.2, 6.3), layout='constrained')
    ax.imshow(values, origin='lower', cmap=colors, vmin=0, vmax=1)
    for b, row in enumerate(values):
        for a, value in enumerate(row):
            color = 'white' if value < .15 or value > .85 else '#172c29'
            ax.text(a, b, f'{value:.0%}', ha='center', va='center', color=color)
    ax.set(xticks=range(7), yticks=range(7), xlabel='Points won by A', ylabel='Points won by B')
    ax.set_title(f'A serves first  ·  Service points won: A {a_serve:.0%}, B {b_serve:.0%}', pad=12)
    fig.suptitle('How likely is A to win the tiebreak?', fontsize=18, fontweight='bold')
    return fig


if __name__ == '__main__':
    for estimate in [.60, .63, .65, .67, .70]:
        belief, side, expected = opening_trade(estimate)
        print(f'{estimate:.0%}  |  {belief:.1%}  |  {side:4}  |  {100*expected:+.1f} cents')
    import matplotlib as mpl
    with mpl.rc_context({'svg.fonttype': 'none', 'svg.hashsalt': 'score-map'}):
        score_chart().savefig('score-map.svg', metadata={'Date': None})
