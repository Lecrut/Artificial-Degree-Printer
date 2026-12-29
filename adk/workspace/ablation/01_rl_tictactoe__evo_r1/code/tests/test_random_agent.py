import pytest
import random
from collections import Counter
from random_agent import RandomAgent


def test_select_action_returns_int():
    """select_action returns a plain int type."""
    agent = RandomAgent()
    result = agent.select_action([0, 1, 2])
    assert isinstance(result, int)


def test_select_action_result_in_legal_actions():
    """Returned action is always an element of legal_actions."""
    agent = RandomAgent()
    legal = [0, 2, 4, 6, 8]
    for _ in range(50):
        action = agent.select_action(legal)
        assert action in legal


def test_select_action_single_legal_action():
    """When only one legal action exists, it is always returned."""
    agent = RandomAgent()
    for _ in range(20):
        assert agent.select_action([5]) == 5


def test_select_action_training_flag_has_no_effect():
    """The training parameter does not change behaviour (interface contract).

    Both training=True and training=False should behave identically:
    random selection from legal_actions.
    """
    agent = RandomAgent()
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    random.seed(100)
    results_train = [agent.select_action(legal, training=True) for _ in range(100)]
    random.seed(100)
    results_eval = [agent.select_action(legal, training=False) for _ in range(100)]
    assert results_train == results_eval


def test_select_action_is_random_not_deterministic():
    """With many legal actions and many calls, the agent does NOT always
    return the same action — it produces variation (proves randomness)."""
    agent = RandomAgent()
    legal = list(range(9))
    random.seed(42)
    actions = [agent.select_action(legal) for _ in range(200)]
    unique = set(actions)
    # With 9 legal actions and 200 draws, a random agent should produce
    # many distinct values. A deterministic agent returning a fixed value
    # would produce only 1.
    assert len(unique) > 3, (
        "RandomAgent appears deterministic: only {} unique actions in 200 calls".format(len(unique))
    )


def test_select_action_approximately_uniform():
    """Over many draws, every legal action is selected with roughly
    equal frequency (chi-squared style check via min frequency)."""
    agent = RandomAgent()
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    random.seed(123)
    n = 9000
    actions = [agent.select_action(legal) for _ in range(n)]
    counts = Counter(actions)
    expected = n / len(legal)
    # Each action should appear within a reasonable band of the expected count.
    # For 9000 draws / 9 actions, expected = 1000; allow generous tolerance.
    for a in legal:
        assert counts[a] > expected * 0.5, (
            f"Action {a} appeared only {counts[a]} times (expected ~{expected})"
        )
        assert counts[a] < expected * 1.5, (
            f"Action {a} appeared {counts[a]} times (expected ~{expected})"
        )


def test_select_action_reproducible_with_same_seed():
    """Two calls with the same RNG seed produce identical sequences."""
    agent = RandomAgent()
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    random.seed(7)
    seq1 = [agent.select_action(legal) for _ in range(50)]
    random.seed(7)
    seq2 = [agent.select_action(legal) for _ in range(50)]
    assert seq1 == seq2


def test_select_action_default_training_parameter():
    """The training parameter defaults to False and the method works
    when called without it."""
    agent = RandomAgent()
    legal = [3, 5]
    random.seed(0)
    result = agent.select_action(legal)
    assert result in legal


def test_select_action_with_various_legal_action_sets():
    """Works with different sizes and values of legal_actions."""
    agent = RandomAgent()
    test_cases = [
        [0],
        [0, 8],
        [1, 3, 5, 7],
        list(range(9)),
        [2, 4, 6],
    ]
    random.seed(99)
    for legal in test_cases:
        for _ in range(30):
            action = agent.select_action(legal)
            assert action in legal
            assert isinstance(action, int)


def test_select_action_all_actions_covered():
    """Over enough draws, every legal action is chosen at least once
    (an agent that only ever returns a subset fails this)."""
    agent = RandomAgent()
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    random.seed(2024)
    actions = set()
    for _ in range(500):
        actions.add(agent.select_action(legal))
    assert actions == set(legal), (
        f"Missing actions: {set(legal) - actions}"
    )
