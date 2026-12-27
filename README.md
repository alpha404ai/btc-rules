# 14 simple Bitcoin rules, $10,000 each

![12 Bitcoin rules](cover.png)

Everybody has a rule for Bitcoin. This file runs 14 of them on 3,165 real days, with a 0.1% fee on every buy and every sell.

## Run it

You need Python. Nothing else to install, no account, no key.

```
$ python rules.py

2018-04-24 to 2026-12-22, 3,165 days

rule                 $10,000 became  worst drop  trades   won
30-day trend               $179,181        -53%     131    49
RSI over 50                $152,024        -53%     147    38
new 20-day high            $115,656        -55%      63    26
200-day line               $102,518        -64%      31     8
MACD cross                  $57,342        -53%     115    41
do nothing                  $48,600        -77%       1     0
50/200 cross                $41,898        -67%       9     5
25% falling stop            $29,777        -64%      15     6
3 red days                   $9,403        -56%     155    88
weekends                     $7,491        -56%     452   239
RSI under 30                 $6,394        -51%      19    10
lower band                   $4,020        -66%      51    32
5% dip                       $1,450        -88%      81    36
after a green day            $1,282        -88%     851   267
```

## What it shows

- 5 rules beat doing nothing. All five **follow** the price up.
- 6 rules lost money. Most of them buy because the price fell.
- The best rule won only 49 of 131 trades. A few big ones paid for the rest.
- Start in another year and the order changes. Look: 

```
$ python rules.py --since 2022-08-23

2022-08-23 to 2026-12-22, 1,583 days

rule                 $10,000 became  worst drop  trades   won
200-day line                $30,120        -32%      17     6
30-day trend                $27,428        -36%      71    27
RSI over 50                 $25,650        -39%      76    19
new 20-day high             $24,701        -33%      33    11
do nothing                  $21,716        -65%       1     0
```

## Try your own

Each rule is one line in `RULES`. Ask Claude Code: *"Add my rule: [your rule]. Run it next to the others. Don't change anything else."*

Made with Claude Code by [@EnthusiastXBT](https://x.com/EnthusiastXBT).
