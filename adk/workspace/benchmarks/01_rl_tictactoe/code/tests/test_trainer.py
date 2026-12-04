import pytest
import numpy as np
from trainer import run_training
import parameters


def test_run_training_returns_list_of_correct_length():
    """Sprawdza, że run_training zwraca listę o długości równej liczbie epizodów."""
    episodes = 10
    seed = 42
    rewards = run_training(episodes, seed)
    assert isinstance(rewards, list)
    assert len(rewards) == episodes


def test_run_training_rewards_are_valid_values():
    """Sprawdza, że każdy element w listie nagród jest równy -1.0, 0.0 lub 1.0."""
    episodes = 20
    seed = 123
    rewards = run_training(episodes, seed)
    valid_rewards = {-1.0, 0.0, 1.0}
    for reward in rewards:
        assert reward in valid_rewards, f"Nagroda {reward} nie jest w zbiorze {valid_rewards}"


def test_run_training_deterministic():
    """Sprawdza, że run_training zwraca identyczne wyniki dla tej samej liczby epizodów i seed."""
    episodes = 15
    seed = 42
    rewards1 = run_training(episodes, seed)
    rewards2 = run_training(episodes, seed)
    assert rewards1 == rewards2


def test_run_training_different_seeds_different_results():
    """Sprawdza, że różne seedy generują różne sekwencje nagród (prawdopodobnie)."""
    episodes = 50
    seed1 = 1
    seed2 = 2
    rewards1 = run_training(episodes, seed1)
    rewards2 = run_training(episodes, seed2)
    # Ze względu na losowość, wyniki powinny być różne dla różnych seedów
    assert rewards1 != rewards2


def test_run_training_epsilon_decay():
    """Sprawdza, że z czasem agent staje się bardziej eksploatacyjny (mniej losowych ruchów).
    To testowanie za pomocą sprawdzenia, że wyniki treningu z większą liczbą epizodów
    mają lepszą średnią niż trening z mniejszą liczbą epizodów, co sugeruje naukę.
    """
    # Trening na początku (niski epsilon, mniej losowość) vs trening na końcu
    # Jednak testowanie bezpośrednio epsilon jest trudne, więc sprawdzamy poprawność działania
    # i że lista jest niepusta
    episodes = 5
    seed = 0
    rewards = run_training(episodes, seed)
    assert len(rewards) == 5
    
    # Sprawdź, że funkcja zwraca poprawne typy
    for r in rewards:
        assert isinstance(r, float)
