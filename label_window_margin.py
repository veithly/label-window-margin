"""Exact deletion cost of the weakest fixed-width interval in a sparse event stream."""

from collections import Counter
from dataclasses import dataclass
from itertools import groupby
from operator import itemgetter
from typing import Iterable, Mapping


@dataclass(frozen=True)
class Margin:
    cost: int
    start: int
    labels: tuple[int, ...]


def _integer(x: int) -> int:
    if type(x) is not int:
        raise TypeError("integer required")
    return x


def weakest_window(events: Iterable[tuple[int, int]], low: int, high: int,
                   width: int, prices: Mapping[int, int] | None = None) -> Margin:
    """Find the cheapest labels to erase to empty one complete window in [low, high].

    Events are (integer position, integer label). Erasing a label removes ALL its
    events and is charged once. The earliest start wins ties. Prices default to 1.
    """
    low, high, width = map(_integer, (low, high, width))
    if not 1 <= width <= high-low+1:
        raise ValueError("width must be positive and fit the inclusive domain")
    costs = {} if prices is None else dict(prices)
    for label, price in costs.items():
        _integer(label)
        if _integer(price) <= 0:
            raise ValueError("prices must be positive")
    last = high-width+1
    changes = []
    samples = []
    for pos, label in events:
        pos, label = _integer(pos), _integer(label)
        if low <= pos <= high:
            samples.append((pos, label))
            # Window starts seeing this event occupy one closed integer interval.
            first = max(low, pos-width+1)
            end = min(last, pos)
            changes.append((first, label, 1))
            if end < last:
                changes.append((end+1, label, -1))
    if not changes:
        return Margin(0, low, ())
    changes.sort()
    if changes[0][0] > low:
        return Margin(0, low, ())
    counts = Counter()
    total = 0
    best = None
    winning_start = low
    for start, batch in groupby(changes, key=itemgetter(0)):
        for _, label, diff in batch:
            if not counts[label]:
                total += costs.get(label, 1)
            counts[label] += diff
            if not counts[label]:
                total -= costs.get(label, 1)
        if best is None or total < best:
            best, winning_start = total, start
            if not best:
                break
    # Reconstruct once instead of copying the active set on every improvement.
    labels = tuple(sorted({label for pos, label in samples
                           if winning_start <= pos < winning_start+width}))
    return Margin(best, winning_start, labels)
