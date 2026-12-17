# Label Window Margin

Which fixed-width stretch of a sparse integer timeline is cheapest to clear if deleting one label removes **all** of its events? This Python 3.10+ utility gives the exact minimum cost, earliest optimal start, and deletion witness. It needs only the standard library.

    >>> from label_window_margin import weakest_window
    >>> events = [(0, 7), (1, 7), (2, 8), (3, 9), (4, 9)]
    >>> weakest_window(events, 0, 4, 2)
    Margin(cost=1, start=0, labels=(7,))
    >>> weakest_window(events, 0, 4, 2, prices={7: 4})
    Margin(cost=1, start=3, labels=(9,))
    >>> weakest_window([(12, 2)], 10, 13, 2)
    Margin(cost=0, start=10, labels=())

The domain endpoints are inclusive. Each event is an integer position and integer label. Events outside the domain are ignored. Prices are positive integers, defaulting to one. Width must be positive and fit the domain. Duplicate events and labels are allowed.

An event at position x belongs to windows starting from x − width + 1 through x, clipped to the allowed start range. Sweep those intervals' endpoints, grouping coincident changes before comparing costs. A label contributes exactly while its event count is positive, so each plateau's first start is sufficient. Reconstruct the winning labels once. For m events and t supplied prices, this takes O(m log(m + 1) + t) time and O(m + t) memory under usual constant-time hashing and arithmetic assumptions, independent of the number of possible starts.

Run `python -m unittest -q` and `python -m doctest README.md`. Tests include 4,374 exhaustive and 4,000 seeded random direct comparisons. MIT.
