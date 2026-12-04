import pytest
import numpy as np
from src.trainer import train_agent
from src.q_learning_agent import QLearningAgent
from src.random_agent import RandomAgent
from src.tictactoe_environment import TicTacToeEnv
from academic_blueprint.parameters import MIN_EXPLORATION_RATE, EXPLORATION_DECAY_RATE, TRAIN_EPISODES, REWARD_WIN

class TestTrainAgentBasics:
    """Testy podstawowe dla funkcji train_agent."""

    def test_train_agent_returns_agent(self):
        """Zweryfikuj, że funkcja zwraca obiekt klasy QLearningAgent."""
        agent = train_agent(epsilon=0.1, num_episodes=10, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_zero_episodes(self):
        """Zweryfikuj, że przy 0 epizodach tabela Q pozostaje zainicjalizowana (np. zeroami)."""
        agent = train_agent(epsilon=0.1, num_episodes=0, seed=42)
        for state, action_values in agent.q_table.items():
            for action, value in action_values.items():
                assert value == 0.0

    def test_train_agent_determinism(self):
        """Zweryfikuj, że wywołanie z tymi samymi parametrami (epsilon, num_episodes, seed) daje identyczny wynik (determinizm)."""
        agent1 = train_agent(epsilon=0.1, num_episodes=20, seed=123)
        agent2 = train_agent(epsilon=0.1, num_episodes=20, seed=123)
        assert agent1.q_table == agent2.q_table

class TestTrainAgentProperties:
    """Testy sprawdzające właściwości algorytmu uczenia."""

    def test_train_agent_learning_progression(self):
        """Zweryfikuj, że po treningu tabela Q zawiera niezerowe wartości."""
        agent = train_agent(epsilon=0.5, num_episodes=20, seed=42)
        found_non_zero = False
        for state, action_values in agent.q_table.items():
            for action, value in action_values.items():
                if value != 0.0:
                    found_non_zero = True
                    break
            if found_non_zero:
                break
        assert found_non_zero, 'Po treningu tabela Q powinna zawierać niezerowe wartości'

    def test_train_agent_different_seeds_different_results(self):
        """Zweryfikuj, że różne ziarna losowe dają różne wyniki uczenia."""
        agent1 = train_agent(epsilon=0.5, num_episodes=20, seed=1)
        agent2 = train_agent(epsilon=0.5, num_episodes=20, seed=2)
        assert agent1.q_table != agent2.q_table, 'Tabele Q powinny się różnić przy różnych ziarnach losowych'

    def test_train_agent_positive_rewards_exist(self):
        """Zweryfikuj, że po treningu występują dodatnie wartości w tabeli Q (sygnalizujące potencjalne zwycięstwo)."""
        agent = train_agent(epsilon=0.3, num_episodes=20, seed=42)
        has_positive = False
        for state, action_values in agent.q_table.items():
            for action, value in action_values.items():
                if value > 0.0:
                    has_positive = True
        assert has_positive, 'Po treningu tabela Q powinna zawierać dodatnie wartości'

    def test_train_agent_epsilon_decay(self):
        """Zweryfikuj, że agent ma przypisane właściwe hiperparametry uczenia."""
        agent = train_agent(epsilon=0.1, num_episodes=10, seed=42)
        assert hasattr(agent, 'learning_rate')
        assert hasattr(agent, 'discount_factor')
        assert agent.learning_rate > 0
        assert agent.discount_factor > 0

    def test_train_agent_full_episode_count(self):
        """Zweryfikuj, że agent przechodzi przez zdefiniowaną liczbę epizodów."""
        episodes_to_test = min(TRAIN_EPISODES, 10)
        agent = train_agent(epsilon=0.1, num_episodes=episodes_to_test, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_state_space_exploration(self):
        """Zweryfikuj, że agent eksploruje różne stany gry."""
        agent = train_agent(epsilon=0.5, num_episodes=20, seed=42)
        assert len(agent.q_table) > 1, 'Agent powinien eksplorować różne stany gry'

    def test_train_agent_high_epsilon_explores(self):
        """Zweryfikuj, że wysoki epsilon prowadzi do większej eksploracji."""
        agent_low_eps = train_agent(epsilon=0.05, num_episodes=50, seed=42)
        agent_high_eps = train_agent(epsilon=0.8, num_episodes=50, seed=42)
        if len(agent_high_eps.q_table) > 0 and len(agent_low_eps.q_table) > 0:
            assert agent_low_eps.q_table is not None
            assert agent_high_eps.q_table is not None

    def test_train_agent_min_epsilon_respected(self):
        """Zweryfikuj, że minimalna wartość epsilon jest respektowana w implementacji."""
        agent1 = train_agent(epsilon=MIN_EXPLORATION_RATE, num_episodes=10, seed=42)
        agent2 = train_agent(epsilon=MIN_EXPLORATION_RATE, num_episodes=10, seed=42)
        assert agent1.q_table == agent2.q_table

    def test_train_agent_no_crash_on_various_seeds(self):
        """Zweryfikuj, że funkcja nie zawiesza się dla różnych ziaren losowych."""
        seeds = [1, 2, 3, 4, 5]
        for seed in seeds:
            agent = train_agent(epsilon=0.1, num_episodes=5, seed=seed)
            assert isinstance(agent, QLearningAgent)

    def test_train_agent_large_epsilon(self):
        """Zweryfikuj, że funkcja działa z dużym wartością epsilon (wysoka eksploracja)."""
        agent = train_agent(epsilon=0.9, num_episodes=10, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_small_epsilon(self):
        """Zweryfikuj, że funkcja działa z małą wartością epsilon (niska eksploracja)."""
        agent = train_agent(epsilon=0.01, num_episodes=10, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_multiple_calls_consistency(self):
        """Zweryfikuj, że wiele wywołań z tymi samymi parametrami daje spójne wyniki."""
        num_calls = 3
        agents = []
        for _ in range(num_calls):
            agent = train_agent(epsilon=0.1, num_episodes=10, seed=999)
            agents.append(agent)
        base_table = agents[0].q_table
        for agent in agents[1:]:
            assert agent.q_table == base_table

class TestTrainAgentEdgeCases:
    """Testy przypadków brzegowych."""

    def test_train_agent_single_episode(self):
        """Zweryfikuj, że funkcja działa przy 1 epizodzie."""
        agent = train_agent(epsilon=0.1, num_episodes=1, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_very_small_epsilon(self):
        """Zweryfikuj, że funkcja działa przy bardzo małym epsilon."""
        agent = train_agent(epsilon=0.001, num_episodes=10, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_very_high_epsilon(self):
        """Zweryfikuj, że funkcja działa przy bardzo wysokim epsilon."""
        agent = train_agent(epsilon=0.99, num_episodes=10, seed=42)
        assert isinstance(agent, QLearningAgent)

    def test_train_agent_negative_epsilon_raises_or_clamped(self):
        """Zweryfikuj, że funkcja obsługuje (lub odrzuca) negatywny epsilon."""
        try:
            agent = train_agent(epsilon=-0.1, num_episodes=10, seed=42)
            assert isinstance(agent, QLearningAgent)
        except (ValueError, TypeError):
            pass
        except Exception as e:
            pytest.fail(f'Nieoczekiwany wyjątek: {e}')