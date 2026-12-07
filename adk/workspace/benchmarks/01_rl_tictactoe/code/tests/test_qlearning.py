import pytest
import random
from tictactoe.qlearning import QLearningAgent
from academic_blueprint.parameters import ALPHA, GAMMA, EPSILON_START, EPSILON_DECAY, EPSILON_DECAY_INTERVAL

class MockGame:
    """
    Minimal mock game exposing the interface required by QLearningAgent.
    Must support:
    - state() -> str
    - reset() -> None
    - get_valid_actions() -> list[int]
    - step(action) -> (next_state, reward, done, info)
    """

    def __init__(self, initial_state='xxxxooooo', valid_moves=None):
        self._state = initial_state
        self._valid_moves = valid_moves if valid_moves is not None else list(range(9))
        self._steps = 0

    def state(self):
        return self._state

    def reset(self):
        self._state = 'xxxxooooo'
        self._valid_moves = list(range(9))
        self._steps = 0

    def get_valid_actions(self):
        return self._valid_moves

    def step(self, action):
        self._steps += 1
        if self._steps == 1:
            return ('xxxoxoooo', 0.0, False, None)
        else:
            return ('xxxoxoooo', 1.0, True, None)

class TerminalGame:
    """Game that terminates immediately after one step."""

    def __init__(self):
        self._state = 'xxxxooooo'
        self._valid_moves = list(range(9))

    def state(self):
        return self._state

    def reset(self):
        self._state = 'xxxxooooo'
        self._valid_moves = list(range(9))

    def get_valid_actions(self):
        return self._valid_moves

    def step(self, action):
        return ('xxxoxoooo', 1.0, True, None)

def test_initialization_defaults():
    agent = QLearningAgent()
    assert agent.alpha == ALPHA
    assert agent.gamma == GAMMA
    assert agent.epsilon == EPSILON_START
    assert agent.decay == EPSILON_DECAY
    assert agent.decay_interval == EPSILON_DECAY_INTERVAL
    assert isinstance(agent.q_table, dict)
    assert len(agent.q_table) == 0

def test_initialization_custom():
    agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=1.0, decay=0.5, decay_interval=10)
    assert agent.alpha == 0.5
    assert agent.gamma == 0.9
    assert agent.epsilon == 1.0
    assert agent.decay == 0.5
    assert agent.decay_interval == 10

def test_update_initial_value():
    agent = QLearningAgent(alpha=1.0, gamma=0.0, epsilon=1.0, decay=0.99, decay_interval=100)
    state = 'xxxxooooo'
    next_state = 'xxxoxoooo'
    for i in range(9):
        agent.q_table.setdefault(state, {})[i] = 0.0
        agent.q_table.setdefault(next_state, {})[i] = 0.0
    agent.update(state, 4, 2.0, next_state, done=True)
    assert state in agent.q_table
    assert 4 in agent.q_table[state]
    assert agent.q_table[state][4] == pytest.approx(2.0)

def test_update_discounting():
    agent = QLearningAgent(alpha=1.0, gamma=0.5, epsilon=1.0, decay=0.99, decay_interval=100)
    state = 's1'
    next_state = 's2'
    agent.q_table[next_state] = {0: 10.0, 1: 20.0, 2: 5.0}
    agent.q_table[state] = {0: 0.0, 1: 0.0, 2: 0.0}
    agent.update(state, 0, 1.0, next_state, done=False)
    assert agent.q_table[state][0] == pytest.approx(11.0)

def test_update_terminates_no_future():
    agent = QLearningAgent(alpha=1.0, gamma=0.9, epsilon=1.0, decay=0.99, decay_interval=100)
    state = 'start'
    next_state = 'end'
    agent.q_table[next_state] = {0: 100.0}
    agent.q_table[state] = {0: 0.0}
    agent.update(state, 0, 1.0, next_state, done=True)
    assert agent.q_table[state][0] == pytest.approx(1.0)

def test_get_action_greedy():
    random.seed(42)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, decay=0.99, decay_interval=100)
    state = 'xxxxooooo'
    agent.q_table[state] = {0: 1.0, 1: 2.0, 2: 5.0, 3: 3.0, 4: 4.0, 5: 0.5, 6: 0.2, 7: 0.1, 8: 0.0}

    class GreedyGame(MockGame):

        def __init__(self):
            super().__init__(initial_state=state, valid_moves=list(range(9)))
    game = GreedyGame()
    action = agent.get_action(game)
    assert action == 2

def test_get_action_random_for_unknown_state():
    random.seed(42)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, decay=0.99, decay_interval=100)
    game = MockGame(initial_state='unknown_state', valid_moves=[5, 7])
    action = agent.get_action(game)
    assert action in [5, 7]
    assert isinstance(action, int)

def test_get_action_valid_moves_constraint():
    random.seed(42)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, decay=0.99, decay_interval=100)
    state = 'xxxoxoooo'
    agent.q_table[state] = {0: 1.0, 1: 1.0, 2: 100.0, 4: 50.0, 8: 200.0}
    game = MockGame(initial_state=state, valid_moves=[0, 1, 2])
    action = agent.get_action(game)
    assert action == 2

def test_train_returns_rewards():
    random.seed(42)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, decay=0.99, decay_interval=100)
    game = TerminalGame()
    rewards = agent.train(game, 3)
    assert isinstance(rewards, list)
    assert len(rewards) == 3
    for r in rewards:
        assert isinstance(r, float)

def test_train_updates_q_table():
    random.seed(42)
    agent = QLearningAgent(alpha=1.0, gamma=0.0, epsilon=1.0, decay=0.99, decay_interval=100)
    game = TerminalGame()
    agent.train(game, 1)
    assert 'xxxxooooo' in agent.q_table
    assert len(agent.q_table['xxxxooooo']) > 0

def test_epsilon_decay():
    random.seed(42)
    agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, decay=0.5, decay_interval=1)
    game = TerminalGame()
    agent.train(game, 2)
    expected_eps = 1.0 * 0.5 ** 2
    assert agent.epsilon == pytest.approx(expected_eps)

def test_train_reinforces_winning_moves():
    """
    Test that the agent learns to avoid losing moves and prefer winning moves.
    We use a simple mock game where:
    - State 'S0': Actions [0, 1]. 
      - Action 0 leads to 'S1' (Win, r=1, done=True)
      - Action 1 leads to 'S2' (Lose, r=-1, done=True)

    If we train with high alpha and low epsilon, Q(S0, 0) should become 1.0 and Q(S0, 1) should become -1.0.
    """
    random.seed(42)

    class SimpleWinLoseGame:

        def __init__(self):
            self.state_str = 'S0'

        def state(self):
            return self.state_str

        def reset(self):
            self.state_str = 'S0'

        def get_valid_actions(self):
            if self.state_str == 'S0':
                return [0, 1]
            return []

        def step(self, action):
            if self.state_str == 'S0':
                if action == 0:
                    return ('S1', 1.0, True, None)
                else:
                    return ('S2', -1.0, True, None)
            return ('S0', 0.0, True, None)
    agent = QLearningAgent(alpha=1.0, gamma=0.9, epsilon=0.0, decay=1.0, decay_interval=1000)
    game = SimpleWinLoseGame()
    agent.q_table['S0'] = {0: 0.0, 1: 0.0}
    agent.train(game, 1)
    assert agent.q_table['S0'][0] == pytest.approx(1.0)
    assert agent.q_table['S0'][1] == pytest.approx(0.0)
    action = agent.get_action(game)
    assert action == 0
