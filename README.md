# knapsack-dp-compare

The 0/1 knapsack problem solved four ways, so the tradeoffs can be measured instead of argued about: a full DP table, a rolling one-row DP, branch and bound with a fractional bound, and the greedy value-per-weight heuristic.

## Layout

```
knapsack/solvers.py     dp_table, dp_1d, dp_selection, branch_and_bound, greedy_ratio
tests/test_solvers.py   6 tests
demo.py                 the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
instance: 40 items, capacity 800, total weight 1378, total value 1863
optimum: 1644 using 26 items, weight 795
greedy ratio picks: 1644 (0.0% below optimum)

exact solvers agree: True

solver           value  median ms
dp_table          1644       2.17
dp_1d             1644       1.51
branch_bound      1644       0.04
greedy_ratio      1644       0.01

200 random instances (20 items, capacity 200): greedy below optimum in 97 of them
gap when it loses: mean 1.5%, worst 4.0%
branch and bound matched the DP optimum on 200 of 200 instances
```

`python -m pytest -q`:

```
......                                                                   [100%]
6 passed in 0.01s
```

## What the numbers say

- On a 40-item instance with capacity 800, the optimum is 1644 using 26 items at weight 795. All three exact solvers return it.
- Median of nine runs each: `dp_table` 2.17 ms, `dp_1d` 1.51 ms, `branch_and_bound` 0.04 ms, `greedy_ratio` 0.01 ms.
- Greedy happened to hit the optimum on that instance. Across 200 random 20-item instances it fell short 97 times, by 1.5% on average and 4.0% at worst.
- Branch and bound matched the DP optimum on all 200 of those instances.
- The test suite checks all three exact solvers against brute force on 40 random small instances.

## Limits

- Weights must be integers, because the DP is indexed by capacity. Fractional weights need scaling first.
- Those timings are one machine on small instances. `dp_table` memory is O(n * capacity); raise the capacity to 10^6 and it stops being an option, which is the whole point of `dp_1d`.
- Branch and bound is exponential in the worst case. These random instances are easy for it; adversarial ones with correlated weights and values are not.
- The 1.5% greedy gap is an observation on this generator, not a guarantee. Greedy's worst case is unbounded in general.
