import pytest
from src.random_agent import RandomAgent

class TestRandomAgent:
    """Tests for the RandomAgent class."""

    def test_init_with_seed(self):
        """Test that initializing with a seed stores it correctly."""
        seed_value = 42
        agent = RandomAgent(seed=seed_value)
        assert agent.seed == seed_value

    def test_init_with_default_seed(self):
        """Test that initializing without a seed stores None."""
        agent = RandomAgent()
        assert agent.seed is None

    def test_choose_action_returns_valid_action(self):
        """Test that choose_action returns an action from the available_actions list."""
        agent = RandomAgent(seed=0)
        state = (0, 1, 2)
        available_actions = [0, 1, 2]
        
        action = agent.choose_action(state, available_actions)
        assert action in available_actions

    def test_choose_action_empty_raises_value_error(self):
        """Test that choose_action raises ValueError for empty available_actions."""
        agent = RandomAgent(seed=0)
        state = (0, 1, 2)
        available_actions = []
        
        with pytest.raises(ValueError):
            agent.choose_action(state, available_actions)

    def test_reproducibility_with_seed(self):
        """Test that agents with the same seed produce the same action sequence."""
        agent1 = RandomAgent(seed=123)
        agent2 = RandomAgent(seed=123)
        
        state = (1, 0, 0)
        available_actions = [1, 2, 3, 4, 5]
        
        action1 = agent1.choose_action(state, available_actions)
        action2 = agent2.choose_action(state, available_actions)
        
        assert action1 == action2

    def test_different_seeds_yield_different_results(self):
        """Test that agents with different seeds likely produce different actions.
        
        This test uses a large enough sample to ensure a difference with high probability.
        Note: This is a statistical test, not a deterministic one, but with small action spaces
        and different seeds, it's extremely likely to differ within a few tries.
        """
        agent1 = RandomAgent(seed=1)
        agent2 = RandomAgent(seed=2)
        
        state = (1, 2, 3)
        available_actions = list(range(9))
        
        # Run multiple times to ensure we catch a difference
        differences_found = False
        for _ in range(50):
            a1 = agent1.choose_action(state, available_actions)
            a2 = agent2.choose_action(state, available_actions)
            if a1 != a2:
                differences_found = True
                break

        # It is possible, though unlikely, that they match for all 50 trials,
        # but for a random agent this should almost certainly happen.
        assert differences_found, "Agents with different seeds should produce different actions"

    def test_single_action_always_returns_that_action(self):
        """Test that if only one action is available, it is always returned."""
        agent = RandomAgent(seed=99)
        state = (0, 0, 0)
        available_actions = [5]

        for _ in range(10):
            action = agent.choose_action(state, available_actions)
            assert action == 5
