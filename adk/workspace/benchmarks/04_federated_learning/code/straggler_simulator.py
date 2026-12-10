"""Simulate client dropout (stragglers) by deterministically selecting active clients per communication round using seeded randomness."""
import numpy as np

def select_active_clients(total_clients: int, straggler_count: int, seed: int, round_idx: int) -> list[int]:
    """Return a sorted list of client indices that are active in the given communication round, after excluding stragglers selected via seeded RNG. The seed combined with round_idx ensures reproducible and independent dropout patterns across rounds. If straggler_count >= total_clients, returns an empty list. If straggler_count <= 0, returns all client indices [0, total_clients). Uses numpy.random.default_rng seeded with seed, then applies a per-round offset derived from round_idx to ensure each round produces a different but deterministic subset. Returns list[int] of length total_clients - straggler_count (clamped to [0, total_clients])."""
    raise NotImplementedError
