"""0/1 knapsack four ways, so the tradeoffs can be measured instead of argued about.

dp_table     full O(n*W) table, easy to read, O(n*W) memory
dp_1d        rolling one-row table, same answer, O(W) memory
dp_selection the table kept around so the chosen items can be reported
branch_bound depth-first search with a fractional-relaxation bound, exact, often skips most nodes
greedy_ratio sort by value/weight and take what fits, fast, not always optimal
"""
from __future__ import annotations

from typing import Sequence


def _check(weights: Sequence[int], values: Sequence[int], capacity: int) -> None:
    if len(weights) != len(values):
        raise ValueError("weights and values must be the same length")
    if capacity < 0:
        raise ValueError("capacity must not be negative")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must not be negative")
    if any(value < 0 for value in values):
        raise ValueError("values must not be negative")


def dp_table(weights: Sequence[int], values: Sequence[int], capacity: int) -> int:
    """Best value with a full two-dimensional table."""
    _check(weights, values, capacity)
    count = len(weights)
    table = [[0] * (capacity + 1) for _ in range(count + 1)]
    for i in range(1, count + 1):
        weight = weights[i - 1]
        value = values[i - 1]
        row = table[i]
        previous = table[i - 1]
        for room in range(capacity + 1):
            row[room] = previous[room]
            if weight <= room:
                candidate = previous[room - weight] + value
                if candidate > row[room]:
                    row[room] = candidate
    return table[count][capacity]


def dp_1d(weights: Sequence[int], values: Sequence[int], capacity: int) -> int:
    """Best value with one rolling row, iterating capacity downward."""
    _check(weights, values, capacity)
    best = [0] * (capacity + 1)
    for weight, value in zip(weights, values):
        for room in range(capacity, weight - 1, -1):
            candidate = best[room - weight] + value
            if candidate > best[room]:
                best[room] = candidate
    return best[capacity]


def dp_selection(weights: Sequence[int], values: Sequence[int], capacity: int):
    """Best value plus the indices of the items that produce it."""
    _check(weights, values, capacity)
    count = len(weights)
    table = [[0] * (capacity + 1) for _ in range(count + 1)]
    for i in range(1, count + 1):
        weight = weights[i - 1]
        value = values[i - 1]
        row = table[i]
        previous = table[i - 1]
        for room in range(capacity + 1):
            row[room] = previous[room]
            if weight <= room:
                candidate = previous[room - weight] + value
                if candidate > row[room]:
                    row[room] = candidate
    chosen = []
    room = capacity
    for i in range(count, 0, -1):
        if table[i][room] != table[i - 1][room]:
            chosen.append(i - 1)
            room -= weights[i - 1]
    chosen.reverse()
    return table[count][capacity], chosen


def branch_and_bound(weights: Sequence[int], values: Sequence[int], capacity: int) -> int:
    """Exact search ordered by value density, pruned with the fractional bound."""
    _check(weights, values, capacity)
    order = sorted(range(len(weights)), key=lambda i: values[i] / weights[i] if weights[i] else float("inf"),
                   reverse=True)
    ordered = [(weights[i], values[i]) for i in order]
    count = len(ordered)
    suffix_value = [0] * (count + 1)
    for position in range(count - 1, -1, -1):
        suffix_value[position] = suffix_value[position + 1] + ordered[position][1]

    best = 0

    def bound(position: int, room: int, value: int) -> float:
        remaining = room
        total = value
        for weight, item_value in ordered[position:]:
            if weight == 0:
                total += item_value
            elif weight <= remaining:
                remaining -= weight
                total += item_value
            else:
                total += item_value * remaining / weight
                break
        return total

    def search(position: int, room: int, value: int) -> None:
        nonlocal best
        if value > best:
            best = value
        if position == count or value + suffix_value[position] <= best:
            return
        weight, item_value = ordered[position]
        if weight <= room:
            search(position + 1, room - weight, value + item_value)
        if bound(position + 1, room, value) > best:
            search(position + 1, room, value)

    search(0, capacity, 0)
    return best


def greedy_ratio(weights: Sequence[int], values: Sequence[int], capacity: int) -> int:
    """Take items in decreasing value-per-weight order while they fit."""
    _check(weights, values, capacity)
    order = sorted(range(len(weights)), key=lambda i: values[i] / weights[i] if weights[i] else float("inf"),
                   reverse=True)
    total = 0
    room = capacity
    for index in order:
        if weights[index] <= room:
            room -= weights[index]
            total += values[index]
    return total
