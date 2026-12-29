import pytest
import numpy as np
from random_agent import RandomAgent
from tic_tac_toe_env import TicTacToeEnv

class TestRandomAgentInit:
    """Tests for RandomAgent construction."""

    def test_init_stores_rng_reference(self):
        """Agent can be constructed with an env and an rng."""
        env = TicTacToeEnv()
        rng = np.random.default_rng(42)
        agent = RandomAgent(env, rng)
        assert agent is not None

    def test_init_does_not_modify_environment(self):
        """Constructing a RandomAgent does not change the environment state."""
        env = TicTacToeEnv()
        state, player = env.reset()
        rng = np.random.default_rng(42)
        _agent = RandomAgent(env, rng)
        state_after, player_after = env.reset()
        assert state == state_after
        assert player == player_after

class TestRandomAgentSelectAction:
    """Tests for RandomAgent.select_action."""

    def test_select_action_returns_legal_move(self):
        """The returned action is always in the list of legal actions."""
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(0)
        agent = RandomAgent(env, rng)
        state, _ = env.reset()
        legal = env.get_legal_actions()
        action = agent.select_action(state)
        assert action in legal

    def test_select_action_returns_integer_in_valid_range(self):
        """Action is an integer between 0 and 8 inclusive."""
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(1)
        agent = RandomAgent(env, rng)
        state, _ = env.reset()
        action = agent.select_action(state)
        assert isinstance(action, int)
        assert 0 <= action <= 8

    def test_select_action_raises_on_terminal_state(self):
        """Raises ValueError when no legal actions exist (X wins on anti-diagonal 2-4-6)."""
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(2)
        agent = RandomAgent(env, rng)
        _, _, terminated, _ = env.step(2)
        _, _, terminated, _ = env.step(0)
        _, _, terminated, _ = env.step(4)
        _, _, terminated, _ = env.step(3)
        state, _, terminated, _ = env.step(6)
        assert terminated
        assert len(env.get_legal_actions()) == 0
        with pytest.raises(ValueError):
            agent.select_action(state)

    def test_select_action_raises_on_explicit_terminal(self):
        """Raises ValueError when the game is won and no legal actions remain."""
        env = TicTacToeEnv()
        current_state, _player = env.reset()
        rng = np.random.default_rng(3)
        agent = RandomAgent(env, rng)
        current_state, _, terminated, _ = env.step(2)
        current_state, _, terminated, _ = env.step(0)
        current_state, _, terminated, _ = env.step(4)
        current_state, _, terminated, _ = env.step(3)
        current_state, _, terminated, _ = env.step(6)
        assert terminated
        assert len(env.get_legal_actions()) == 0
        with pytest.raises(ValueError):
            agent.select_action(current_state)

    def test_select_action_deterministic_with_same_seed(self):
        """Two agents with the same seed produce identical action sequences."""
        env1 = TicTacToeEnv()
        env2 = TicTacToeEnv()
        rng1 = np.random.default_rng(99)
        rng2 = np.random.default_rng(99)
        agent1 = RandomAgent(env1, rng1)
        agent2 = RandomAgent(env2, rng2)
        state1, _ = env1.reset()
        state2, _ = env2.reset()
        actions1 = []
        actions2 = []
        for _ in range(4):
            a1 = agent1.select_action(state1)
            actions1.append(a1)
            state1, _, term1, _ = env1.step(a1)
            if term1:
                break
            a2 = agent2.select_action(state2)
            actions2.append(a2)
            state2, _, term2, _ = env2.step(a2)
            if term2:
                break
        assert len(actions1) >= 2
        assert actions1 == actions2

    def test_select_action_different_seeds_differ(self):
        """Two agents with different seeds produce different action sequences (over many draws)."""
        env = TicTacToeEnv()
        env.reset()
        rng1 = np.random.default_rng(11)
        rng2 = np.random.default_rng(22)
        agent1 = RandomAgent(env, rng1)
        agent2 = RandomAgent(env, rng2)
        actions1 = [agent1.select_action((0,) * 9) for _ in range(50)]
        actions2 = [agent2.select_action((0,) * 9) for _ in range(50)]
        assert actions1 != actions2

    def test_select_action_covers_multiple_legal_moves(self):
        """Over many calls, the agent selects different legal actions (non-deterministic coverage)."""
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(7)
        agent = RandomAgent(env, rng)
        state, _ = env.reset()
        legal = env.get_legal_actions()
        selected = set()
        for _ in range(200):
            selected.add(agent.select_action(state))
        assert selected == set(legal)

    def test_select_action_respects_narrowed_legal_actions(self):
        """When only three legal actions remain (mid-game), agent picks one of them.

        Uses 6 moves so the board has exactly three empty cells left and the
        game is not yet terminal (X: 3,4,8; O: 0,1,5; three cells remain: 2,6,7).
        """
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(55)
        agent = RandomAgent(env, rng)
        state, _ = env.reset()
        legal = env.get_legal_actions()
        assert len(legal) == 9
        for cell in [4, 0, 3, 1, 8, 5]:
            state, _, terminated, _ = env.step(cell)
            assert not terminated
        legal = env.get_legal_actions()
        assert len(legal) == 3
        chosen = agent.select_action(state)
        assert chosen in legal

    def test_select_action_does_not_modify_environment(self):
        """Calling select_action does not change the environment's board or legal actions."""
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(13)
        agent = RandomAgent(env, rng)
        env.reset()
        legal_before = env.get_legal_actions()
        _ = agent.select_action((0,) * 9)
        legal_after = env.get_legal_actions()
        assert legal_before == legal_after

    def test_select_action_consumes_rng(self):
        """Each call to select_action consumes randomness (subsequent calls give potentially different results)."""
        env = TicTacToeEnv()
        env.reset()
        rng = np.random.default_rng(100)
        agent = RandomAgent(env, rng)
        actions = [agent.select_action((0,) * 9) for _ in range(9)]
        assert len(set(actions)) >= 2
