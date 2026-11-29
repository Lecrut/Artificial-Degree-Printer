import numpy as np
import params
from trainer import run_training
from qlearner import QLearningAgent

class TestRunTraining:
    """Tests for the run_training function."""

    def test_run_training_returns_tuple_with_agent(self):
        """Test that run_training returns a tuple containing rewards list and agent."""
        seed = 42
        results, agent = run_training(seed)
        assert isinstance(results, list)
        assert isinstance(agent, QLearningAgent), 'Second element of result must be a QLearningAgent instance'

    def test_run_training_episodes_match_params(self):
        """Test that the length of returned rewards matches params.N_EPISODES."""
        seed = 123
        results, _ = run_training(seed)
        assert len(results) == params.N_EPISODES, f'Expected {params.N_EPISODES} episodes, got {len(results)}'

    def test_run_training_rewards_are_numeric(self):
        """Test that all returned rewards are numeric types."""
        seed = 42
        results, _ = run_training(seed)
        for r in results:
            assert isinstance(r, (int, float)), f'Reward must be numeric, got {type(r)}'

    def test_run_training_agent_has_q_table(self):
        """Test that the returned agent has a non-empty q_table after training."""
        seed = 42
        _, agent = run_training(seed)
        # After training on tic-tac-toe, Q-table should have entries
        assert len(agent.q_table) > 0, 'Q-table should contain data after training'

    def test_run_training_determinism(self):
        """Test that identical seeds produce identical rewards and agent state."""
        seed = 99
        results1, agent1 = run_training(seed)
        results2, agent2 = run_training(seed)
        
        # Rewards should be identical
        assert np.array_equal(results1, results2), 'Rewards must be deterministic for same seed'
        
        # Q-tables should be identical (comparing list of dicts/arrays requires item-wise or allclose check)
        # Since q_table is likely a dict mapping state to values, compare contents
        assert len(agent1.q_table) == len(agent2.q_table), 'Q-table sizes must match'
        for key in agent1.q_table:
            val1 = np.array(agent1.q_table[key])
            val2 = np.array(agent2.q_table[key])
            assert np.allclose(val1, val2), f'Q-values for state {key} differ between runs'
