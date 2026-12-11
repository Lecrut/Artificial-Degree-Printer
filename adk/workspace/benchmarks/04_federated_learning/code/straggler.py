"""Simulate client dropout (stragglers) by randomly selecting a subset of clients to participate in each federated training round."""

def select_participating_clients(n_clients: int, fraction: float, seed: int) -> list[int]:
    """Return a sorted list of unique client indices (ints in [0, n_clients)) that participate in a round.

    Exactly ceil(n_clients * fraction) clients are selected uniformly at random
    without replacement. If fraction >= 1.0 all clients [0, n_clients) are
    returned. If fraction <= 0.0 an empty list is returned. Two calls with the
    same (n_clients, fraction, seed) always produce the same list (deterministic
    via numpy Generator with the given seed). The returned list is always sorted
    in ascending order.
    """
    import math
    import numpy as np
    if fraction >= 1.0:
        return list(range(n_clients))
    if fraction <= 0.0:
        return []
    n_select = math.ceil(n_clients * fraction)
    n_select = min(n_select, n_clients)
    rng = np.random.default_rng(seed)
    selected = rng.choice(n_clients, size=n_select, replace=False)
    return sorted((int(i) for i in selected))
