import random

import pytest

from knapsack import branch_and_bound, dp_1d, dp_selection, dp_table, greedy_ratio


def brute_force(weights, values, capacity):
    best = 0
    for mask in range(1 << len(weights)):
        weight = value = 0
        for i in range(len(weights)):
            if mask >> i & 1:
                weight += weights[i]
                value += values[i]
        if weight <= capacity and value > best:
            best = value
    return best


def test_known_instance():
    weights, values = [1, 3, 4, 5], [1, 4, 5, 7]
    for solver in (dp_table, dp_1d, branch_and_bound):
        assert solver(weights, values, 7) == 9


def test_all_exact_solvers_agree_with_brute_force():
    rng = random.Random(7)
    for _ in range(40):
        n = rng.randint(1, 9)
        weights = [rng.randint(0, 12) for _ in range(n)]
        values = [rng.randint(0, 20) for _ in range(n)]
        capacity = rng.randint(0, 25)
        expected = brute_force(weights, values, capacity)
        assert dp_table(weights, values, capacity) == expected
        assert dp_1d(weights, values, capacity) == expected
        assert branch_and_bound(weights, values, capacity) == expected


def test_selection_reports_a_feasible_optimum():
    weights, values = [2, 3, 4, 5], [3, 4, 5, 6]
    best, chosen = dp_selection(weights, values, 7)
    assert best == dp_table(weights, values, 7)
    assert sum(weights[i] for i in chosen) <= 7
    assert sum(values[i] for i in chosen) == best


def test_greedy_can_be_suboptimal():
    # equal density, so ratio order is arbitrary and the cheap pick can block the good one
    assert greedy_ratio([1, 50], [1, 50], 50) == 1
    assert dp_table([1, 50], [1, 50], 50) == 50


def test_edges():
    assert dp_table([], [], 10) == 0
    assert dp_1d([], [], 10) == 0
    assert branch_and_bound([], [], 10) == 0
    assert dp_table([5], [9], 0) == 0
    assert dp_table([5], [9], 4) == 0
    assert dp_table([0, 0], [3, 4], 0) == 7          # free items
    assert dp_1d([0, 0], [3, 4], 0) == 7


def test_validation():
    with pytest.raises(ValueError):
        dp_table([1, 2], [1], 3)
    with pytest.raises(ValueError):
        dp_table([1], [1], -1)
    with pytest.raises(ValueError):
        dp_1d([-1], [1], 3)
    with pytest.raises(ValueError):
        branch_and_bound([1], [-1], 3)
