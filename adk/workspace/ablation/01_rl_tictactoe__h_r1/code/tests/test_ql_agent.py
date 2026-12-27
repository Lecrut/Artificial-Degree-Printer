import numpy as np
import pytest

import parameters as params
from ql_agent import (
    QLearningAgent,
    OPTIMISTIC_INIT_VALUE,
    LINEAR_DECAY_START,
    LINEAR_DECAY_END,
    LINEAR_DECAY_EPISODES,
    DEFAULT_EPSILON,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_agent(init_level="zeros", lr=None, gamma=None, epsilon=None, seed=0):
    """Create an agent with default parameters from the parameters module."""
    return QLearningAgent(
        init_level=init_level,
        learning_rate=lr if lr is not None else params.LEARNING_RATE,
        discount_factor=gamma if gamma is not None else params.DISCOUNT_FACTOR,
        epsilon=epsilon if epsilon is not None else DEFAULT_EPSILON,
        seed=seed,
    )


# ---------------------------------------------------------------------------
# Constants sanity
# ---------------------------------------------------------------------------

class TestConstants:
    def test_optimistic_init_value_positive(self):
        assert OPTIMISTIC_INIT_VALUE > 0

    def test_linear_decay_bounds(self):
        assert LINEAR_DECAY_START > LINEAR_DECAY_END
        assert LINEAR_DECAY_START <= 1.0
        assert LINEAR_DECAY_END >= 0.0

    def test_linear_decay_episodes_positive(self):
        assert isinstance(LINEAR_DECAY_EPISODES, int)
        assert LINEAR_DECAY_EPISODES > 0

    def test_default_epsilon_range(self):
        assert 0.0 < DEFAULT_EPSILON < 1.0


# ---------------------------------------------------------------------------
# __init__
# ---------------------------------------------------------------------------

class TestInit:
    def test_attributes_stored(self):
        agent = _make_agent(init_level="zeros", lr=0.1, gamma=0.9, epsilon=0.2, seed=42)
        assert agent.learning_rate == 0.1
        assert agent.discount_factor == 0.9
        assert agent.epsilon == 0.2
        assert agent.seed == 42
        assert agent.init_level == "zeros"

    def test_q_table_is_dict(self):
        agent = _make_agent()
        assert isinstance(agent.q_table, dict)

    def test_valid_init_levels(self):
        for level in params.INIT_LEVELS:
            agent = _make_agent(init_level=level)
            assert agent.init_level == level
            assert isinstance(agent.q_table, dict)


# ---------------------------------------------------------------------------
# select_action
# ---------------------------------------------------------------------------

class TestSelectAction:
    def test_returns_int_in_legal_actions(self):
        agent = _make_agent(seed=1)
        agent.set_state("_________")
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        chosen = agent.select_action(legal, current_epsilon=0.0)
        assert isinstance(chosen, int)
        assert chosen in legal

    def test_epsilon_one_always_exploration(self):
        """With epsilon=1.0 every call must be random; over many draws all
        legal actions should appear at least once (positive test for
        exploration logic)."""
        agent = _make_agent(seed=7)
        agent.set_state("_________")
        legal = [0, 1, 2]
        chosen = set()
        for _ in range(200):
            chosen.add(agent.select_action(legal, current_epsilon=1.0))
        assert chosen == set(legal), (
            f"With epsilon=1.0 expected all actions, got {chosen}"
        )

    def test_epsilon_zero_exploits_q_values(self):
        """After a clear Q-value signal, epsilon=0 must pick the best action."""
        agent = _make_agent(init_level="zeros", seed=10)
        state = "XXO.OO.XX"
        agent.set_state(state)
        agent.q_table[(state, 4)] = 100.0
        agent.q_table[(state, 0)] = 0.0
        agent.q_table[(state, 8)] = 0.0
        legal = [0, 4, 8]
        chosen = agent.select_action(legal, current_epsilon=0.0)
        assert chosen == 4

    def test_determinism_same_seed(self):
        """Two agents with the same seed must produce identical action sequences."""
        actions_a, actions_b = [], []
        legal = list(range(9))
        for agent_list in (actions_a, actions_b):
            agent = _make_agent(seed=99)
            agent.set_state("_________")
            for _ in range(50):
                agent_list.append(
                    agent.select_action(legal, current_epsilon=0.5)
                )
        assert actions_a == actions_b

    def test_before_set_state_returns_random(self):
        """Before set_state is called the agent falls back to random."""
        agent = _make_agent(seed=3)
        legal = [0, 1, 2]
        chosen = agent.select_action(legal, current_epsilon=0.0)
        assert isinstance(chosen, int)
        assert chosen in legal

    def test_single_legal_action(self):
        """When only one action is legal it must always be returned."""
        agent = _make_agent(seed=5)
        agent.set_state("XXXOO....")
        for eps in (0.0, 0.5, 1.0):
            assert agent.select_action([4], current_epsilon=eps) == 4


# ---------------------------------------------------------------------------
# set_state / get_state_value
# ---------------------------------------------------------------------------

class TestStateManagement:
    def test_get_state_value_unseen_zeros(self):
        agent = _make_agent(init_level="zeros")
        assert agent.get_state_value("_________") == 0.0

    def test_get_state_value_unseen_optimistic(self):
        agent = _make_agent(init_level="optimistic")
        assert agent.get_state_value("_________") == OPTIMISTIC_INIT_VALUE

    def test_get_state_value_reflects_updates(self):
        """After an update with positive reward the state value should
        increase above the default — positive test that learning works."""
        agent = _make_agent(init_level="zeros", lr=0.5, gamma=0.0)
        state = "XXO.OO.XX"
        next_state = "XXXOOOXX."
        agent.set_state(state)
        agent.update(state, action=0, next_state=next_state, reward=1.0, done=True)
        val = agent.get_state_value(state)
        assert val > 0.0, f"State value should be positive after reward, got {val}"

    def test_set_state_updates_internal_state(self):
        """After set_state, select_action with epsilon=0 should exploit
        Q-values for the *current* state, not a previous one."""
        agent = _make_agent(init_level="zeros")
        s1, s2 = "________X", "________.X"
        agent.q_table[(s1, 3)] = 50.0
        agent.q_table[(s2, 5)] = 50.0
        agent.set_state(s1)
        assert agent.select_action([3, 5], current_epsilon=0.0) == 3
        agent.set_state(s2)
        assert agent.select_action([3, 5], current_epsilon=0.0) == 5


# ---------------------------------------------------------------------------
# update
# ---------------------------------------------------------------------------

class TestUpdate:
    def test_q_table_grows(self):
        agent = _make_agent()
        agent.set_state("_________")
        agent.update("_________", 0, "X________", reward=0.0, done=False)
        assert ("_________", 0) in agent.q_table

    def test_terminal_update_no_bootstrapping(self):
        """When done=True, the target is reward only (no future value).
        With lr=1.0 and reward=1.0, Q should equal 1.0."""
        agent = _make_agent(init_level="zeros", lr=1.0, gamma=0.9)
        s, ns = "________X", "XXXOOOXX."
        agent.set_state(s)
        agent.q_table[(ns, 0)] = 999.0
        agent.update(s, action=4, next_state=ns, reward=1.0, done=True)
        assert abs(agent.q_table[(s, 4)] - 1.0) < 1e-9

    def test_non_terminal_uses_bootstrap(self):
        """When done=False, the target includes gamma * max Q(s')."""
        lr, gamma = 1.0, 0.9
        agent = _make_agent(init_level="zeros", lr=lr, gamma=gamma)
        s, ns = "________X", "XX.O.O..X"
        agent.set_state(s)
        agent.q_table[(ns, 3)] = 10.0
        agent.update(s, action=4, next_state=ns, reward=0.0, done=False)
        assert abs(agent.q_table[(s, 4)] - 9.0) < 1e-9

    def test_update_negative_reward(self):
        """Losing reward (-1) with done=True and lr=1.0 gives Q = -1."""
        agent = _make_agent(init_level="zeros", lr=1.0, gamma=0.9)
        s, ns = "XXOO.XX.X", "XXOO.XXOXX"
        agent.set_state(s)
        agent.update(s, action=0, next_state=ns, reward=-1.0, done=True)
        assert abs(agent.q_table[(s, 0)] - (-1.0)) < 1e-9

    def test_learning_improves_value(self):
        """Multiple positive-reward updates should monotonically increase
        the Q-value toward the reward — positive learning test."""
        agent = _make_agent(init_level="zeros", lr=0.5, gamma=0.0)
        s, ns = "________X", "XXXOOOXX."
        agent.set_state(s)
        prev = agent.get_state_value(s)
        for _ in range(20):
            agent.update(s, action=2, next_state=ns, reward=1.0, done=True)
        current = agent.get_state_value(s)
        assert current > prev

    def test_update_creates_next_state_entries(self):
        """After an update with optimistic init, the (state, action) key
        must be created lazily in q_table per the init rule."""
        agent = _make_agent(init_level="optimistic")
        s, ns = "________X", "XX.O.O..X"
        agent.set_state(s)
        agent.update(s, action=4, next_state=ns, reward=0.0, done=False)
        # The update must have created an entry for (s, action) in q_table
        assert (s, 4) in agent.q_table, (
            f"Expected q_table entry for ({s!r}, 4) after update"
        )


# ---------------------------------------------------------------------------
# set_schedule / get_current_epsilon
# ---------------------------------------------------------------------------

class TestEpsilonSchedule:
    @pytest.mark.parametrize("level_tuple", params.EPSILON_SCHEDULE_LEVELS)
    def test_set_schedule_valid_levels(self, level_tuple):
        # EPSILON_SCHEDULE_LEVELS is list[tuple[str, float|None]];
        # set_schedule expects only the string name, not the full tuple.
        schedule_level = level_tuple[0]
        agent = _make_agent()
        agent.set_schedule(schedule_level, total_steps=100)
        eps = agent.get_current_epsilon(0)
        assert isinstance(eps, float)
        assert 0.0 <= eps <= 1.0

    def test_fixed_schedule_constant(self):
        """For a fixed schedule the epsilon must not change with step."""
        fixed_levels = [
            name for name, val in params.EPSILON_SCHEDULE_LEVELS if val is not None
        ]
        if not fixed_levels:
            pytest.skip("No fixed epsilon schedule levels defined")
        level = fixed_levels[0]
        agent = _make_agent()
        agent.set_schedule(level, total_steps=100)
        expected = agent.get_current_epsilon(0)
        for step in (0, 10, 50, 100, 200):
            assert agent.get_current_epsilon(step) == expected

    def test_linear_decay_endpoints(self):
        """At step 0, epsilon should be LINEAR_DECAY_START; at step
        total_steps, it should be LINEAR_DECAY_END."""
        total = LINEAR_DECAY_EPISODES
        agent = _make_agent()
        has_linear = any(
            name == "linear_decay" for name, _ in params.EPSILON_SCHEDULE_LEVELS
        )
        if not has_linear:
            pytest.skip("No linear_decay schedule defined")
        agent.set_schedule("linear_decay", total_steps=total)
        eps_start = agent.get_current_epsilon(0)
        eps_end = agent.get_current_epsilon(total)
        assert abs(eps_start - LINEAR_DECAY_START) < 1e-9
        assert abs(eps_end - LINEAR_DECAY_END) < 1e-9

    def test_linear_decay_clamped(self):
        """Outside [0, total_steps] the value must be clamped."""
        total = 100
        agent = _make_agent()
        has_linear = any(
            name == "linear_decay" for name, _ in params.EPSILON_SCHEDULE_LEVELS
        )
        if not has_linear:
            pytest.skip("No linear_decay schedule defined")
        agent.set_schedule("linear_decay", total_steps=total)
        assert agent.get_current_epsilon(-10) == pytest.approx(LINEAR_DECAY_START)
        assert agent.get_current_epsilon(total + 50) == pytest.approx(LINEAR_DECAY_END)

    def test_linear_decay_monotone_decreasing(self):
        """Epsilon must decrease (or stay equal) as step increases within
        the schedule range."""
        total = 200
        agent = _make_agent()
        has_linear = any(
            name == "linear_decay" for name, _ in params.EPSILON_SCHEDULE_LEVELS
        )
        if not has_linear:
            pytest.skip("No linear_decay schedule defined")
        agent.set_schedule("linear_decay", total_steps=total)
        prev = agent.get_current_epsilon(0)
        for step in range(1, total + 1):
            cur = agent.get_current_epsilon(step)
            assert cur <= prev + 1e-12, (
                f"Epsilon increased at step {step}: {prev} -> {cur}"
            )
            prev = cur

    def test_linear_decay_intermediate_value(self):
        """At the midpoint the epsilon should be approximately the midpoint
        of the range — verifies linear interpolation."""
        total = 100
        agent = _make_agent()
        has_linear = any(
            name == "linear_decay" for name, _ in params.EPSILON_SCHEDULE_LEVELS
        )
        if not has_linear:
            pytest.skip("No linear_decay schedule defined")
        agent.set_schedule("linear_decay", total_steps=total)
        mid = agent.get_current_epsilon(total // 2)
        expected_mid = LINEAR_DECAY_START + (LINEAR_DECAY_END - LINEAR_DECAY_START) * 0.5
        assert abs(mid - expected_mid) < 0.02


# ---------------------------------------------------------------------------
# Integration: learning without external dependencies
# ---------------------------------------------------------------------------

class TestLearningIntegration:
    def test_agent_learns_winning_position_via_update_loop(self):
        """Simulate a series of updates where a specific action always
        receives a positive reward; after the loop the Q-value for that
        action must be positive and the agent should prefer it with
        epsilon=0 — positive test that learning produces correct
        action selection without importing external modules."""
        agent = _make_agent(init_level="zeros", lr=0.5, gamma=0.9, seed=77)
        state = "XX.O.O..X"
        terminal_win = "XXXOO.O.X"
        agent.set_state(state)
        # Simulate 30 winning transitions for action 1
        for _ in range(30):
            agent.update(state, action=1, next_state=terminal_win, reward=1.0, done=True)
        # Action 1 should now have a high Q-value
        q1 = agent.q_table[(state, 1)]
        assert q1 > 0.0, f"Q-value for winning action should be positive, got {q1}"
        # Action selection with epsilon=0 should pick action 1
        agent.set_state(state)
        agent.q_table[(state, 0)] = 0.0
        agent.q_table[(state, 8)] = 0.0
        chosen = agent.select_action([0, 1, 8], current_epsilon=0.0)
        assert chosen == 1, f"Agent should select winning action 1, got {chosen}"

    def test_optimistic_agent_starts_with_optimistic_values(self):
        """An optimistic agent should have state values equal to
        OPTIMISTIC_INIT_VALUE for unseen states."""
        agent = _make_agent(init_level="optimistic")
        assert agent.get_state_value("_________") == OPTIMISTIC_INIT_VALUE
        assert agent.get_state_value("XXXOOO.XX") == OPTIMISTIC_INIT_VALUE