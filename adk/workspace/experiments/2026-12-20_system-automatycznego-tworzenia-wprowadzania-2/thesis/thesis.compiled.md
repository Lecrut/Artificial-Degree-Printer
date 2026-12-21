## Chapter 1: Introduction
Formal problem statement, research hypothesis, and measurable engineering objectives.

## Chapter 2: Related Work
Critical review of contemporary state-of-the-art literature (2023--2026) and research gap identification.

## Chapter 3: System Architecture and Formal Methodology
Component decomposition, functional interfaces, and mathematical formalisms.
\begin{figure}[htbp]
\centering
\begin{tikzpicture}
  \node[draw, rectangle, rounded corners] (input) {Input Task};
  \node[draw, rectangle, rounded corners, right of=input, node distance=3.2cm] (model) {Proposed Model};
  \draw[->] (input) -- (model);
\end{tikzpicture}
\caption{Proposed computational pipeline schematic.}
\label{fig:arch_tikz}
\end{figure}

\begin{table}[htbp]
\centering
\caption{Symbolically Verified Configuration Hyperparameters}
\begin{tabular}{ll}
\toprule
\textbf{AST Symbol} & \textbf{Grounding Value} \\
\midrule
LEARNING\_RATE & \texttt{\ref_ast{config.py:LEARNING_RATE}} \\
\bottomrule
\end{tabular}
\label{tab:config_hyperparameters}
\end{table}

## Chapter 4: Algorithmic Implementation
Concrete realization in \texttt{core.py} with type signatures and invariants.

## Chapter 5: Empirical Evaluation and Discussion
Comparative empirical evaluation against baseline approaches:
\begin{figure}[htbp]
\centering
\includegraphics[width=0.48\textwidth]{figures/comparison_chart.pdf}
\caption{Empirical convergence and benchmark comparison.}
\label{fig:comparison_chart}
\end{figure}

## Chapter 6: Conclusion and Future Work
Validation of the research hypothesis, engineering limitations, and planned future directions.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [kod] Import error in make gif.py: Traceback (most recent call last):
2. [kod] Import error in progress.py: Traceback (most recent call last):
3. [kod] Import error in redundant tests.py: Traceback (most recent call last):
4. [kod] Import error in conftest.py: Traceback (most recent call last):
5. [kod] Import error in failed vertex project.py: Traceback (most recent call last):
6. [kod] Import error in adk sandbox.py: Traceback (most recent call last):
7. [kod] Import error in game project.py: Traceback (most recent call last):
8. [kod] Import error in phased orchestrator.py: Traceback (most recent call last):
9. [wskaźnik] ref ast config.py:LEARNING RATE : File 'config.py' does not exist Closest existing targets: adk/core/language.py:LANGUAGES.
10. [zadanie] T9 (FAILED): Implement evaluator.py: Orchestrates the full experiment by sweeping factor levels, running both baseline and proposed harness on each configuration, aggregating metrics and writing results.csv.. Implement every name its inter…
11. [zadanie] T10 (FAILED): Chapter 1 (Wprowadzenie) in thesis.md: Problem automatyzacji tworzenia i modyfikacji projektów informatycznych, cel pracy, zakres i teza badawcza.
12. [zadanie] T11 (FAILED): Chapter 2 (Prace pokrewne) in thesis.md: Stan wiedzy w dziedzinie automatyzacji projektów software'owych z wykorzystaniem LLM oraz systemów wieloetapowych.
13. [zadanie] T12 (FAILED): Chapter 3 (Architektura systemu i metodologia formalna) in thesis.md: Formalny model hipergrafowy projektu, architektura wielowarstwowego orchestratora i mechanizmy sterujące przebiegiem zadań.
14. [błąd harnessu] T12: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/co…
15. [zadanie] T13 (FAILED): Chapter 4 (Implementacja algorytmiczna) in thesis.md: Realizacja systemu w języku Python — moduły, integracja modeli LLM, narzędzia i punkt wejścia.
16. [błąd harnessu] T13: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/co…
17. [zadanie] T14 (FAILED): Chapter 5 (Ocena empiryczna i dyskusja) in thesis.md: Protokół eksperymentu porównawczego, wyniki pomiarów i analiza wydajności obu wariantów harnessu.
18. [błąd harnessu] T14: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/co…
19. [zadanie] T15 (FAILED): Chapter 6 (Podsumowanie i kierunki dalszych badań) in thesis.md: Weryfikacja tezy badawczej, wkład pracy i propozycje rozwoju systemu.
20. [błąd harnessu] T15: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/co…
21. [błąd harnessu] R1 1: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['baseline runner.py']
22. [zadanie] R3 1 (FAILED): Three attempts failed: results.csv does not contain rows for every task size level (small, medium, large). ROOT CAUSE: run experiment always applies SMOKE OVERRIDES (which sets NUM TASKS=1, SEEDS=[42]) regardless of whether…
23. [zadanie] D1 3 (FAILED): Unit tests of generate tasks, generate task, inject failures from task generator.py in tests/test task generator.py, through the declared interface only.
24. [zadanie] D1 5 (FAILED): Implement evaluator.py: Orchestrates the full experiment by sweeping every combination of task size and complexity factor levels, running both baseline and proposed harness on each configuration, aggregating metrics and writ…
25. [zadanie] D1 6 (FAILED): Chapter 1 (Wprowadzenie) in thesis.md: Problem automatyzacji tworzenia i modyfikacji projektów informatycznych, cel pracy, zakres i teza badawcza.
26. [błąd harnessu] D1 6: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
27. [zadanie] D1 7 (FAILED): Chapter 2 (Prace pokrewne) in thesis.md: Stan wiedzy w dziedzinie automatyzacji projektów software'owych z wykorzystaniem LLM oraz systemów wieloetapowych.
28. [błąd harnessu] D1 7: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
29. [zadanie] D1 8 (FAILED): Chapter 3 (Architektura systemu i metodologia formalna) in thesis.md: Formalny model hipergrafowy projektu, architektura wielowarstwowego orchestratora i mechanizmy sterujące przebiegiem zadań.
30. [błąd harnessu] D1 8: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
31. [zadanie] D1 9 (FAILED): Chapter 4 (Implementacja algorytmiczna) in thesis.md: Realizacja systemu w języku Python — moduły, integracja modeli LLM, narzędzia i punkt wejścia.
32. [błąd harnessu] D1 9: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
33. [zadanie] D1 10 (FAILED): Chapter 5 (Ocena empiryczna i dyskusja) in thesis.md: Protokół eksperymentu porównawczego, wyniki pomiarów i analiza wydajności obu wariantów harnessu.
34. [błąd harnessu] D1 10: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/…
35. [zadanie] D1 11 (FAILED): Chapter 6 (Podsumowanie i kierunki dalszych badań) in thesis.md: Weryfikacja tezy badawczej, wkład pracy i propozycje rozwoju systemu.
36. [błąd harnessu] D1 11: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/…
37. [zadanie] D2 1 (FAILED): Unit tests of generate tasks, generate task, inject failures from task generator.py in tests/test task generator.py, through the declared interface only.
38. [zadanie] D2 2 (FAILED): Implement evaluator.py: Orchestrates the full experiment by sweeping every combination of task size and complexity factor levels, running both baseline and proposed harness on each configuration, aggregating metrics and writ…
39. [zadanie] D2 3 (FAILED): Chapter 1 (Wprowadzenie) in thesis.md: Problem automatyzacji tworzenia i modyfikacji projektów informatycznych, cel pracy, zakres i teza badawcza.
40. [błąd harnessu] D2 3: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
41. [zadanie] D2 4 (FAILED): Chapter 2 (Prace pokrewne) in thesis.md: Stan wiedzy w dziedzinie automatyzacji projektów software'owych z wykorzystaniem LLM oraz systemów wieloetapowych.
42. [błąd harnessu] D2 4: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
43. [zadanie] D2 5 (FAILED): Chapter 3 (Architektura systemu i metodologia formalna) in thesis.md: Formalny model hipergrafowy projektu, architektura wielowarstwowego orchestratora i mechanizmy sterujące przebiegiem zadań.
44. [błąd harnessu] D2 5: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
45. [zadanie] D2 6 (FAILED): Chapter 4 (Implementacja algorytmiczna) in thesis.md: Realizacja systemu w języku Python — moduły, integracja modeli LLM, narzędzia i punkt wejścia.
46. [błąd harnessu] D2 6: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
47. [zadanie] D2 7 (FAILED): Chapter 5 (Ocena empiryczna i dyskusja) in thesis.md: Protokół eksperymentu porównawczego, wyniki pomiarów i analiza wydajności obu wariantów harnessu.
48. [błąd harnessu] D2 7: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
49. [zadanie] D2 8 (FAILED): Chapter 6 (Podsumowanie i kierunki dalszych badań) in thesis.md: Weryfikacja tezy badawczej, wkład pracy i propozycje rozwoju systemu.
50. [błąd harnessu] D2 8: Ten sam błąd przetrwał zmianę promptu agenta; przyczyna leży poza agentem (routing, kontrakt, narzędzie). Pliki: ['adk/core/language.py', 'adk/core/llm.py', 'adk/mocks/agents.py', 'adk/mocks/recorded pathfinding.py', 'adk/workspace/c…
51. [zadanie] R4 1 (FAILED): Fix run experiment: the smoke-mode branch must NOT reduce the set of factor levels. Previous attempts still produced results.csv missing task size levels (small/medium/large). Remove the filter smoke levels helper and its us…
52. [zadanie] R4 2 (FAILED): Fix collection failure. All previous attempts were rejected for ANSWER REJECTED or failed with KeyError 'low' during test collection (not execution), indicating the file has a syntax error or imports something that does not…
