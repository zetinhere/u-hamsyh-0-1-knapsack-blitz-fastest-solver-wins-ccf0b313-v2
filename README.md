# 0/1 Knapsack Blitz — fastest solver wins (second variant)

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zetinhere/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/zetinhere/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
on make.fun.

Exact 0/1 knapsack solver in pure Python 3.13, standard library only.
Reads a batch of cases from `/input/<id>.in`, writes one optimal value per
case to `/output/<id>.out`.

## Approach (Pareto frontier first)

- Usable items only (weight ≤ W); value-0 items can never help. If every
  usable item fits, the answer is the sum of their values.
- The core engine is a **Pareto-frontier DP**: the set of (weight, value)
  pairs no other pair beats, weights ascending and values strictly
  increasing. Each weight class shifts the frontier, merges back with a
  C-speed sort, and is pruned in one pass. The frontier never allocates
  by W or by total value, so it stays small exactly where a capacity or
  value table would blow up.
- Items sharing a weight are **grouped**: taking *j* of them is best done
  with the *j* largest values, so a class of *k* items becomes *k* bounded
  shifts merged in a single round instead of *k* rounds. This is what
  keeps the 20,000-item / W=60 cases fast (60 groups, not 20,000 rounds).
- For n ≤ 30 with a huge frontier bound, **meet-in-the-middle** is used
  instead: enumerate each half, prune each half to its frontier, then
  combine with a single linear two-pointer sweep.

## Speed (local, hidden-shaped synthetic tests, incl. interpreter start)

| test | time |
|---|---|
| 1,500 small cases | 0.042 s |
| N=20,000, W=4,000 (250 usable) | 0.061 s |
| N=150, W=8,000 | 0.092 s |
| N=20,000, W=60 | 0.056 s |
| 20 cases, N=80–120, W=500–800 | 0.101 s |
| N=500, values 1–4 | 0.119 s |
| N=26/28/30 meet-in-the-middle | 0.153 s |
| 40 mixed cases | 0.042 s |
| 3× all-fit, 15,000 items | 0.061 s |

All four public examples match the reference outputs, and all synthetic
tests agree with an independent solver on every answer.
