import pytest
import numpy as np
from collections import Counter

from random_agent import RandomAgent


class TestRandomAgentInit:
    """Tests for RandomAgent.__init__."""

    def test_seed_creates_rng_attribute(self):
        """Agent constructed with a seed must have a numpy Generator as rng."""
        agent = RandomAgent(seed=42)
        assert isinstance(agent.rng, np.random.Generator)

    def test_none_seed_creates_rng_attribute(self):
        """Agent constructed with seed=None must still have a numpy Generator as rng."""
        agent = RandomAgent()
        assert isinstance(agent.rng, np.random.Generator)

    def test_same_seed_produces_identical_sequence(self):
        """Two agents with the same seed must produce the same action sequence."""
        legal_actions = list(range(9))
        agent1 = RandomAgent(seed=123)
        agent2 = RandomAgent(seed=123)
        actions1 = [agent1.select_action(0, legal_actions) for _ in range(50)]
        actions2 = [agent2.select_action(0, legal_actions) for _ in range(50)]
        assert actions1 == actions2

    def test_different_seeds_produce_different_sequences(self):
        """Two agents with different seeds must produce different action sequences (with high probability)."""
        legal_actions = list(range(9))
        agent1 = RandomAgent(seed=1)
        agent2 = RandomAgent(seed=2)
        actions1 = [agent1.select_action(0, legal_actions) for _ in range(100)]
        actions2 = [agent2.select_action(0, legal_actions) for _ in range(100)]
        assert actions1 != actions2


class TestRandomAgentSelectAction:
    """Tests for RandomAgent.select_action."""

    def test_returned_action_is_in_legal_actions(self):
        """select_action must return an element from the provided legal_actions list."""
        agent = RandomAgent(seed=7)
        legal_actions = [0, 2, 4, 6, 8]
        for _ in range(50):
            action = agent.select_action(0, legal_actions)
            assert action in legal_actions
            assert isinstance(action, int)

    def test_single_legal_action_always_returned(self):
        """When only one legal action exists, it must always be returned."""
        agent = RandomAgent(seed=99)
        for _ in range(20):
            action = agent.select_action(0, [5])
            assert action == 5

    def test_raises_value_error_on_empty_legal_actions(self):
        """select_action must raise ValueError when legal_actions is empty."""
        agent = RandomAgent(seed=0)
        with pytest.raises(ValueError):
            agent.select_action(0, [])

    def test_uniform_distribution_over_legal_actions(self):
        """Over many calls, the agent must select each legal action with roughly uniform frequency."""
        agent = RandomAgent(seed=42)
        legal_actions = [1, 3, 5]
        n_trials = 3000
        counts = Counter()
        for _ in range(n_trials):
            action = agent.select_action(0, legal_actions)
            counts[action] += 1
        expected = n_trials / len(legal_actions)
        for act in legal_actions:
            assert counts[act] > 0, f"Action {act} was never selected"
            # Allow generous tolerance since this is a statistical test
            assert abs(counts[act] - expected) < expected * 0.25, (
                f"Action {act} count {counts[act]} deviates too much from expected {expected}"
            )

    def test_observation_does_not_affect_selection(self):
        """The observation parameter must be ignored; same legal_actions yield same sequence."""
        legal_actions = [0, 1, 2, 3, 4]
        agent1 = RandomAgent(seed=55)
        agent2 = RandomAgent(seed=55)
        # Use different observation values but same legal_actions
        obs_seq1 = [10, 20, 30, 40, 50]
        obs_seq2 = [0, 0, 0, 0, 0]
        actions1 = [agent1.select_action(obs_seq1[i], legal_actions) for i in range(5)]
        actions2 = [agent2.select_action(obs_seq2[i], legal_actions) for i in range(5)]
        assert actions1 == actions2

    def test_each_call_advances_rng(self):
        """Each call to select_action must advance the internal RNG state (not return a constant)."""
        agent = RandomAgent(seed=77)
        legal_actions = list(range(9))
        # Draw enough actions that not all can be the same
        actions = [agent.select_action(0, legal_actions) for _ in range(50)]
        # With 9 possible actions and 50 draws, probability of all same is negligible
        unique_actions = set(actions)
        assert len(unique_actions) > 1, "RNG does not appear to advance between calls"


class TestRandomAgentReset:
    """Tests for RandomAgent.reset."""

    def test_reset_returns_none(self):
        """reset must return None."""
        agent = RandomAgent(seed=10)
        result = agent.reset()
        assert result is None

    def test_reset_does_not_reseed_rng(self):
        """After reset, the agent must continue from the current RNG state (not re-seed)."""
        legal_actions = list(range(9))
        agent_before = RandomAgent(seed=33)
        agent_after = RandomAgent(seed=33)

        # Advance both agents by the same number of calls
        for _ in range(10):
            agent_before.select_action(0, legal_actions)
            agent_after.select_action(0, legal_actions)

        # Reset agent_after (should not re-seed)
        agent_after.reset()

        # Now draw from both - they should still match since reset doesn't re-seed
        actions_before = [agent_before.select_action(0, legal_actions) for _ in range(20)]
        actions_after_reset = [agent_after.select_action(0, legal_actions) for _ in range(20)]
        assert actions_before == actions_after_reset

    def test_reset_preserves_agent_functionality(self):
        """After reset, the agent must still function correctly."""
        agent = RandomAgent(seed=15)
        legal_actions = [0, 1, 2]
        # Use agent before reset
        action = agent.select_action(0, legal_actions)
        assert action in legal_actions
        # Reset and use again
        agent.reset()
        action = agent.select_action(0, legal_actions)
        assert action in legal_actions
