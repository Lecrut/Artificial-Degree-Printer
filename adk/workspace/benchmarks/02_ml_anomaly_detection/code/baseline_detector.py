"""Wdraża statyczny, jednowymiarowy detektor anomalii oparty na wartości Z."""
import numpy as np
from parameters import Z_THRESHOLD

def fit(X: np.ndarray, y: np.ndarray) -> None:
    """Uczy detektor na macierzy danych X (o wymiarach num_samples x num_channels), obliczając średnią i odchylenie standardowe dla każdego kanału. Argument y jest ignorowany, ponieważ detektor jest niewzorcowany. Zakłada, że dane nie zawierają wartości NaN ani nieskończoności. Przy zerowej wariancji kanału, odchylenie standardowe jest ustawiane na 1.0."""
    global _MEAN, _STD
    _MEAN = np.mean(X, axis=0)
    _STD = np.std(X, axis=0)
    _STD[_STD == 0.0] = 1.0

def predict(X: np.ndarray) -> list[int]:
    """Wypowiedzi detektora dla nowych danych. Zwraca listę liczb całkowitych (0 dla normalnego, 1 dla anomalii) o długości równej liczbie wierszy X. Przy próbkach, dla których wartość Z (suma kwadratów wartości Z wszystkich kanałów) przekracza Z_THRESHOLD, zwracane jest 1, w przeciwnym razie 0. Zakłada, że wywołano metodę fit() przed predict()."""
    scores = get_scores(X)
    return [1 if score > Z_THRESHOLD else 0 for score in scores]

def get_scores(X: np.ndarray) -> list[float]:
    """Wypowiedzi detektora dla nowych danych. Zwraca listę liczb rzeczywistych o długości równej liczbie wierszy X, reprezentujących wartości Z (kwadrat normy euklidesowej wektora wartości Z). Większe wartości oznaczają większe prawdopodobiestwo anomalii. Zakłada, że wywołano metodę fit() przed get_scores()."""
    Z_scores = (X - _MEAN) / _STD
    scores = np.sum(Z_scores ** 2, axis=1)
    return [float(s) for s in scores]
