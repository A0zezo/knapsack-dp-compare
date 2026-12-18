"""Run all four solvers on the same instances and measure the differences."""
import random
import statistics
import time

from knapsack import branch_and_bound, dp_1d, dp_selection, dp_table, greedy_ratio

rng = random.Random(11)
n, capacity = 40, 800
weights = [rng.randint(1, 60) for _ in range(n)]
values = [rng.randint(1, 100) for _ in range(n)]

best, chosen = dp_selection(weights, values, capacity)
print(f"instance: {n} items, capacity {capacity}, total weight {sum(weights)}, total value {sum(values)}")
print(f"optimum: {best} using {len(chosen)} items, weight {sum(weights[i] for i in chosen)}")
print(f"greedy ratio picks: {greedy_ratio(weights, values, capacity)} "
      f"({100 * (best - greedy_ratio(weights, values, capacity)) / best:.1f}% below optimum)")
print()
print("exact solvers agree:", dp_table(weights, values, capacity) == dp_1d(weights, values, capacity)
      == branch_and_bound(weights, values, capacity) == best)

solvers = {
    "dp_table": dp_table,
    "dp_1d": dp_1d,
    "branch_bound": branch_and_bound,
    "greedy_ratio": greedy_ratio,
}
print()
print(f"{'solver':14} {'value':>7} {'median ms':>10}")
for name, solver in solvers.items():
    timings = []
    for _ in range(9):
        start = time.perf_counter()
        result = solver(weights, values, capacity)
        timings.append((time.perf_counter() - start) * 1000)
    print(f"{name:14} {result:7d} {statistics.median(timings):10.2f}")

# how often does greedy lose, and by how much
gaps = []
suboptimal = 0
bb_matches = 0
for _ in range(200):
    n2, cap2 = 20, 200
    w = [rng.randint(1, 40) for _ in range(n2)]
    v = [rng.randint(1, 60) for _ in range(n2)]
    optimum = dp_1d(w, v, cap2)
    approximate = greedy_ratio(w, v, cap2)
    if branch_and_bound(w, v, cap2) == optimum:
        bb_matches += 1
    if approximate < optimum:
        suboptimal += 1
        gaps.append(100 * (optimum - approximate) / optimum)

print()
print(f"200 random instances (20 items, capacity 200): greedy below optimum in {suboptimal} of them")
if gaps:
    print(f"gap when it loses: mean {statistics.mean(gaps):.1f}%, worst {max(gaps):.1f}%")
print(f"branch and bound matched the DP optimum on {bb_matches} of 200 instances")
