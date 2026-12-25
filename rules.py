"""14 simple Bitcoin rules, $10,000 each, real daily prices, 0.1% fee per buy and per sell.

python rules.py                 all rules
python rules.py --since 2022    start later and see who is still good
python rules.py --file eth.csv  your own prices: date,open,high,low,close
"""
import argparse, csv
from datetime import date
from statistics import mean, pstdev

ap = argparse.ArgumentParser()
ap.add_argument("--file", default="btc.csv")
ap.add_argument("--since", default="")
ap.add_argument("--fee", type=float, default=0.001)
A = ap.parse_args()

rows = list(csv.DictReader(open(A.file, encoding="utf-8")))
D = [r["date"] for r in rows]
C = [float(r["close"]) for r in rows]
WARM = 250                                        # days every rule needs before its first trade
START = max(WARM, next((i for i, d in enumerate(D) if d >= A.since), WARM))

avg = lambda n, i: mean(C[i - n + 1:i + 1])
def ema(x, n):
    k, out = 2 / (n + 1), [x[0]]
    for v in x[1:]: out.append(v * k + out[-1] * (1 - k))
    return out
def rsi14():
    out, g, l = [50.0], 0.0, 0.0
    for i in range(1, len(C)):
        d = C[i] - C[i - 1]; u, w = max(d, 0), max(-d, 0)
        if i <= 14: g += u / 14; l += w / 14
        else:       g = (g * 13 + u) / 14; l = (l * 13 + w) / 14
        out.append(100 - 100 / (1 + g / (l or 1e-9)))
    return out
RSI = rsi14()
MACD = [a - b for a, b in zip(ema(C, 12), ema(C, 26))]
SIG = ema([0.0] + MACD[1:], 9)

def latch(buy, sell):                             # buy on one signal, keep until the other
    on = False
    def f(i):
        nonlocal on
        if not on and buy(i): on = True
        elif on and sell(i): on = False
        return on
    return f
def hold(signal, days):                           # buy on a signal, keep for N days
    left = 0
    def f(i):
        nonlocal left
        left = days if signal(i) else left - 1
        return left > 0
    return f
def trailing(share):                              # sell 25% under the best close, come back at a 50-day high
    on, top = True, 0.0
    def f(i):
        nonlocal on, top
        if on:
            top = max(top, C[i])
            if C[i] < top * (1 - share): on = False
        elif C[i] > max(C[i - 50:i]): on, top = True, C[i]
        return on
    return f

RULES = {
    "30-day trend":   lambda: lambda i: C[i] > C[i - 30],
    "RSI over 50":    lambda: lambda i: RSI[i] > 50,
    "new 20-day high": lambda: latch(lambda i: C[i] > max(C[i - 20:i]), lambda i: C[i] < min(C[i - 10:i])),
    "200-day line":   lambda: lambda i: C[i] > avg(200, i),
    "MACD cross":     lambda: lambda i: MACD[i] > SIG[i],
    "do nothing":     lambda: lambda i: True,
    "50/200 cross":   lambda: lambda i: avg(50, i) > avg(200, i),
    "25% falling stop": lambda: trailing(.25),
    "3 red days":     lambda: hold(lambda i: C[i] < C[i-1] < C[i-2] < C[i-3], 5),
    "weekends":       lambda: lambda i: date.fromisoformat(D[i]).weekday() in (4, 5),
    "RSI under 30":   lambda: latch(lambda i: RSI[i] < 30, lambda i: RSI[i] > 55),
    "lower band":     lambda: latch(lambda i: C[i] < avg(20, i) - 2 * pstdev(C[i-19:i+1]), lambda i: C[i] > avg(20, i)),
    "5% dip":         lambda: hold(lambda i: C[i] / C[i - 1] < .95, 7),
    "after a green day": lambda: lambda i: C[i] > C[i - 1],
}

def run(rule, start):
    money, on, top, worst, trades, won, entry = 1e4, False, 1e4, 0.0, 0, 0, 0.0
    for i in range(start, len(C)):
        if on: money *= C[i] / C[i - 1]
        want = rule(i)
        if want != on and i < len(C) - 1:
            money *= 1 - A.fee
            if want: trades += 1; entry = money
            else: won += money > entry
            on = want
        top = max(top, money); worst = min(worst, money / top - 1)
    return money, worst, trades, won

if __name__ == "__main__":
    print(f"{D[START]} to {D[-1]}, {len(C) - START:,} days\n\n{'rule':<20}{'$10,000 became':>15}{'worst drop':>12}{'trades':>8}{'won':>6}")
    for name, make in sorted(RULES.items(), key=lambda r: -run(r[1](), START)[0]):
        m, w, t, n = run(make(), START)
        print(f"{name:<20}{'$' + format(round(m), ','):>15}{w:>12.0%}{t:>8}{n:>6}")
