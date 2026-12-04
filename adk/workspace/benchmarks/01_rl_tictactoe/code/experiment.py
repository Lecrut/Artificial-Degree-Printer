"""Orkiestruje wielokrotne treningi i oceny agenta Q-Learning, symuluje bazę porównawczą (RandomAgent) oraz zapisuje agregowane metryki do results.csv."""
import pandas as pd
import numpy as np
from trainer import run_training
from evaluator import evaluate_agent
from parameters import EPISODES_PER_TRAINING, N_REPEATS, SEEDS, EVAL_EPISODES
from ttt_environment import TicTacToeEnvironment
from random_agent import RandomAgent
from q_learning_agent import QLearningAgent

def run_experiment() -> None:
    """Uruchamia pełny eksperyment porównujący agenta Q-Learning z bazowym graczem losowym. Wykonuje N_REPEATS rund, z których każda trenuje agenta Q-Learning (run_training) z kolejnym ziarnem z SEEDS i ocenia go (evaluate_agent). Dodatkowo symuluje EVAL_EPISODES gier bazowych z użyciem dwóch agentów losowych (TicTacToeEnvironment, RandomAgent), aby obliczyć metryki bazowe (win_rate, avg_moves). Gromadzi wyniki metryk dla metody 'q_learning' (średnia i odchylenie standardowe po N_REPEATS) oraz metody 'random' (wartości z symulacji bazowej). Zapisuje dane do pliku 'results.csv' w formacie tidy: kolumny method, metric, value, std_dev, n_runs, setting. Metody to 'q_learning' i 'random'. Metryki to 'win_rate', 'avg_moves' oraz 'q_value_norm'. Metryka 'q_value_norm' jest obliczana wyłącznie dla metody 'q_learning' (jako norma L2 tabeli Q); dla metody 'random' kolumna value dla tej metryki ma wartość NaN, ponieważ agent losowy nie posiada tabeli Q. Kolumna setting jest pusta, ponieważ eksperyment nie waha parametrów badawczych. Funkcja nie zwraca wartości."""
    raise NotImplementedError
