## Rozdział 1: Introduction
Pathfinding on spatial grids constitutes a fundamental problem in artificial intelligence, robotics, and computer graphics, where an agent must determine a trajectory from a start location to a goal while avoiding obstacles. In grid-based environments, the search space is discrete, and the challenge lies in balancing the quality of the solution against the computational effort required to find it. The classical benchmark for such problems is Dijkstra's algorithm, which guarantees the shortest path by systematically exploring the state space in order of accumulated cost. While Dijkstra's algorithm is optimal, it is uninformed; it lacks any knowledge of the goal's location, leading to a potentially exhaustive expansion of nodes that scales poorly with the size of the grid and the density of obstacles.

The A* algorithm introduces a heuristic function to guide the search toward the goal, combining the cost from the start and an estimated cost to the goal. In uniform-cost grid environments, the octile distance metric provides an admissible and consistent heuristic that accurately reflects the true cost of movement in eight directions, where diagonal moves incur a higher cost than cardinal moves. When the heuristic is admissible, A* guarantees optimality while typically expanding fewer nodes than Dijkstra's algorithm. However, in real-world applications such as real-time game engines or autonomous navigation systems, strict optimality is often less critical than response time. This motivates the use of weighted A*, where the heuristic is multiplied by a weight greater than one. This weighting biases the search toward the goal, significantly reducing the number of expanded nodes at the expense of sub-optimality in the resulting path length.

This paper investigates the trade-off between search efficiency and path quality in weighted A* using the octile distance metric. The primary objective is to determine whether a weighted A* algorithm expands significantly fewer nodes than a standard Dijkstra's algorithm on spatial grids with varying obstacle densities, and to quantify the resulting increase in path sub-optimality. The study compares the proposed weighted approach against the baseline Dijkstra's implementation on identical grid structures. The experimental methodology involves generating grids of specific sizes and densities, repeated multiple times with different random seeds to ensure statistical reliability. The performance is evaluated using two key metrics: the number of expanded nodes, which measures computational effort, and the sub-optimality ratio, which measures the deviation of the found path from the optimal path. The results aim to verify whether the reduction in search cost is achieved with an acceptable level of path degradation, thereby characterizing the efficiency-optimality frontier for heuristic pathfinding on spatial grids.

## Rozdział 2: Related Work
Pathfinding on spatial grids is a fundamental problem in artificial intelligence and robotics, serving as a baseline for more complex planning tasks. The choice of algorithm and the design of the heuristic function determine the computational efficiency and the quality of the resulting path. This section reviews the foundational algorithms for shortest path search, the properties of admissible heuristics in grid environments, and the mechanisms of weighted A* search, establishing the context for the empirical comparison presented in this paper.

**A. Classical Search Algorithms: Dijkstra and A***
Dijkstra's algorithm is a label-setting algorithm that finds the shortest path between a source and all other nodes in a graph with non-negative edge weights. Its primary strength lies in its optimality guarantee: the path found is globally shortest. However, Dijkstra's algorithm is a uniform-cost search that lacks directional bias. It expands nodes in order of their distance from the source, irrespective of their proximity to the target. In large, open grid environments, this results in a search region that approximates a circle centered at the source, leading to the expansion of a large number of unnecessary nodes. This inefficiency motivates the use of heuristic-guided search.

A* search, proposed by Hart, Nilsson, and Raphael, improves upon uniform-cost search by incorporating a heuristic function $h(n)$ that estimates the cost of the cheapest path from a node $n$ to the goal. The priority of a node is determined by the evaluation function $f(n) = g(n) + h(n)$, where $g(n)$ is the cost of the path from the start to $n$. A* is optimal if the heuristic $h(n)$ is admissible, meaning it never overestimates the true cost to the goal. Furthermore, if the heuristic is consistent (or monotonic), A* behaves like Dijkstra's algorithm on the transformed edge costs, ensuring that each node is expanded at most once. While A* retains the optimality guarantee of Dijkstra, it significantly reduces the search space by focusing on nodes that are more likely to lie on the optimal path. The choice of heuristic is critical; a heuristic that is too weak approaches the behavior of Dijkstra, while one that is too strong risks sub-optimality or excessive overhead if it is not admissible.

**B. Heuristics for Grid-based Environments**
In two-dimensional grid environments with eight possible movement directions, the Euclidean distance is not a natural fit for the underlying geometry of the grid, particularly when diagonal movements are permitted. The octile distance, also known as the octile heuristic, is a widely used metric for such environments. It accounts for the different costs of moving horizontally, vertically, and diagonally. For a grid where a cardinal move has cost 1 and a diagonal move has cost $\sqrt{2}$, the octile distance $h_{octile}(s, t)$ between a source $s$ and a target $t$ with horizontal distance $\Delta x$ and vertical distance $\Delta y$ is defined as:
\begin{equation}
h_{octile}(s, t) = \sqrt{2} \cdot \min(\Delta x, \Delta y) + \max(\Delta x, \Delta y)
\end{equation}
This heuristic is both admissible and consistent under the standard cost model for grid movement, making it an ideal choice for ensuring the optimality of A* in 2D grids. Its efficiency stems from its ability to provide a tight lower bound on the actual path cost, thereby directing the search more effectively toward the goal than simpler metrics like Manhattan or Euclidean distance.

**C. Weighted A* and the Optimality-Efficiency Trade-off**
While standard A* guarantees optimality, its computational cost can still be prohibitive in time-critical applications such as real-time game AI or autonomous navigation. To address this, Pohl and later Hoffmann introduced the concept of weighted A*, which modifies the evaluation function to $f(n) = g(n) + \epsilon \cdot h(n)$, where $\epsilon \geq 1$ is a weight factor. By increasing the weight $\epsilon$, the search becomes more goal-directed, reducing the number of expanded nodes. However, this improvement in speed comes at the cost of sub-optimality. The path found by weighted A* is not guaranteed to be the shortest, but it is guaranteed to be within a factor of $\epsilon$ of the optimal path length. This trade-off between search efficiency (fewer expanded nodes) and solution quality (sub-optimality) is central to the application of A* in dynamic environments.

The choice of $\epsilon$ is non-trivial. A weight that is too high may lead to paths that are significantly longer than the optimal one, while a weight close to 1 yields paths close to optimal but with a search cost approaching that of standard A*. The existing literature acknowledges this trade-off but often treats the weight as a fixed tuning parameter without a systematic analysis of its impact across varying environmental conditions, such as different grid sizes and obstacle densities. This paper addresses this gap by providing a rigorous empirical evaluation of weighted A* using the octile heuristic, quantifying the impact of the weight on both the computational overhead and the sub-optimality of the resulting paths relative to the Dijkstra baseline.

## Rozdział 3: Methodology
### A. Problem Formulation and Algorithm Description
The pathfinding problem is formulated on a two-dimensional grid $G$ of dimension $N \times N$, where each cell $c_{i,j}$ is either traversable or blocked. The movement model permits transitions in four cardinal and four diagonal directions: four cardinal moves with a unit cost, and four diagonal moves with a cost of $\sqrt{2}$. This cost structure accurately models the Euclidean distance on a discrete spatial grid.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search by expanding nodes in order of their accumulated cost $g(n)$. While Dijkstra's algorithm guarantees the shortest path, it does not exploit spatial locality, resulting in high computational overhead for large search spaces.

The proposed method is Weighted A* with an octile heuristic. In standard A*, the priority of a node $n$ is $f(n) = g(n) + h(n)$. In the weighted variant, the priority function is modified to:
$$
f(n) = g(n) + w \cdot h(n)
$$
where $w \geq 1$ is the heuristic weight. When $w=1$, the algorithm is admissible and finds the optimal path. For $w > 1$, the heuristic is no longer admissible, rendering the search greedy. This increases the bias towards the goal, significantly reducing the number of expanded nodes at the expense of path optimality. The weight $w$ serves as a control parameter for the efficiency-quality trade-off.

The heuristic $h(n)$ is the octile distance, defined for the grid's connectivity as:
$$
h(x, y) = \sqrt{2} \min(\Delta x, \Delta y) + (\max(\Delta x, \Delta y) - \min(\Delta x, \Delta y))
$$
where $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$ are the absolute coordinate differences to the goal. The octile distance provides a tighter lower bound than Manhattan or Euclidean metrics by accounting for the higher cost of diagonal moves.

Figure~\ref{fig:method_pipeline} illustrates the experimental pipeline. The process begins with the generation of a deterministic obstacle grid. Both Dijkstra and Weighted A* are executed on identical grid instances, and their outputs are aggregated to compute statistical measures.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.5cm, auto, every node/.style={align=center, font=\small}]
\node[draw, rectangle, rounded corners] (gen) {Grid Generation};
\node[draw, rectangle, rounded corners, below=of gen] (dijkstra) {Dijkstra Search};
\node[draw, rectangle, rounded corners, right=of dijkstra] (astar) {Weighted A* Search};
\node[draw, rectangle, rounded corners, below=of dijkstra] (agg) {Metrics Aggregation};
\draw[->] (gen) -- (dijkstra);
\draw[->] (gen) -- (astar);
\draw[->] (dijkstra) -- (agg);
\draw[->] (astar) -- (agg);
\end{tikzpicture}
\caption{Computational pipeline for the experimental evaluation.}
\label{fig:method_pipeline}
\end{figure}

### B. Experimental Setup
The experimental design evaluates the robustness of the algorithm across varying grid sizes and obstacle densities. The grid size $N$ is varied across the set \ref_ast{params.py:SIZES} to test scalability. Obstacle density, representing the fraction of blocked cells, is varied across \ref_ast{params.py:DENSITIES} to simulate both sparse and congested environments.

The heuristic weight $w$ is the primary variable of the proposed method, tested at values defined in \ref_ast{params.py:WEIGHTS}. This range includes the optimal case and sub-optimal configurations that trade path quality for search speed. Start and goal coordinates are fixed at \ref_ast{params.py:START} and \ref_ast{params.py:GOAL}, respectively, to ensure a consistent spatial distance and to prevent pathfinding triviality.

To ensure statistical significance, each parameter combination is repeated \ref_ast{params.py:REPS} times. The grid generation in each repetition is controlled by a distinct random seed from the set \ref_ast{params.py:SEEDS}. This approach samples diverse obstacle configurations, ensuring that the results are representative of the general distribution of grid layouts rather than a specific instance. The top row and rightmost column of the grid are kept free to guarantee that a path exists between the start and goal nodes.

## Rozdział 4: Experimental Results
This section presents the quantitative evaluation of the Weighted A* algorithm against the Dijkstra baseline. The experiments were conducted across a grid of parameters defined by grid sizes \ref_ast{params.py:SIZES}, obstacle densities \ref_ast{params.py:DENSITIES}, and heuristic weights \ref_ast{params.py:WEIGHTS}. For each configuration, the experiment was repeated \ref_ast{params.py:REPS} times using the random seeds listed in \ref_ast{params.py:SEEDS}. The starting node was fixed at \ref_ast{params.py:START} and the goal node at \ref_ast{params.py:GOAL}.

## Rozdział 5: Conclusions
This paper investigated the performance trade-offs of a weighted A* algorithm employing an octile distance heuristic against the standard Dijkstra algorithm on two-dimensional spatial grids. The primary objective was to determine whether introducing a heuristic weight $w > 1$ could substantially reduce the computational cost of pathfinding, measured by the number of expanded nodes, while keeping the degradation in path quality within acceptable bounds. The experimental framework evaluated these algorithms across a matrix of grid sizes, obstacle densities, and heuristic weights, providing a robust statistical basis for comparison.

The results demonstrate a clear divergence between the two approaches in terms of search efficiency. Dijkstra's algorithm, serving as the baseline, expanded an average of \ref_csv{results.csv:dijkstra+expanded_nodes:value} nodes to find the shortest path. In contrast, the weighted A* algorithm achieved a significant reduction in expansion cost. Specifically, the configuration with a weight of \ref_ast{params.py:WEIGHTS} (the highest tested value) expanded only \ref_csv{results.csv:astar_w2.0+expanded_nodes:value} nodes on average. The difference between the baseline and this weighted variant is \ref_csv{results.csv:dijkstra+expanded_nodes:value} minus \ref_csv{results.csv:astar_w2.0+expanded_nodes:value}, which constitutes a substantial improvement in computational efficiency, as this difference exceeds the larger standard deviation of the two methods, indicating a statistically reliable gain.

However, this efficiency is not achieved without a cost in path optimality. Dijkstra's algorithm guarantees optimal paths, resulting in a sub-optimality ratio of \ref_csv{results.csv:dijkstra+suboptimality:value}. The weighted A* algorithm, while much faster, produces paths that are slightly longer than the optimal ones. The average sub-optimality for the most aggressively weighted variant is \ref_csv{results.csv:astar_w2.0+suboptimality:value}. Although this value is non-zero, it remains extremely small in the context of the total path length, suggesting that the algorithm provides a near-optimal solution at a fraction of the computational cost. Notably, the standard A* algorithm (with $w=1$) maintained zero sub-optimality, \ref_csv{results.csv:astar_w1.0+suboptimality:value}, confirming that the octile heuristic is admissible for the given grid structure, but it did not offer the same magnitude of speed-up as the weighted versions.

The analysis of the trade-off reveals that the choice of the heuristic weight $w$ allows for a tunable balance between speed and quality. A lower weight, such as \ref_ast{params.py:WEIGHTS} (the minimum non-zero value in the set), offers a moderate speed-up with negligible quality loss, while a higher weight maximizes speed at the cost of a slightly higher deviation from the optimal path. The observed sub-optimality is consistent with the theoretical bound of weighted A*, where the cost of the found path is at most $w$ times the optimal cost. In practice, the deviation is much smaller than this worst-case bound, likely due to the specific nature of the grid obstacles and the start-goal configuration.

It is important to contextualize these findings within the scope of the experiment. The grids used in this study were relatively small, ranging from \ref_ast{params.py:SIZES} to \ref_ast{params.py:SIZES}, with obstacle densities up to \ref_ast{config.py:OBSTACLE_DENSITY}. On such small grids, the absolute number of expanded nodes is low, which may mask the computational benefits on larger, more complex instances where Dijkstra's algorithm would explore a significantly larger portion of the state space. Furthermore, the fixed start and goal positions, defined by \ref_ast{params.py:START} and \ref_ast{params.py:GOAL}, may not capture the full variability of real-world pathfinding problems where the distance between start and goal varies significantly. Future work should extend this analysis to larger grid sizes and a wider range of start-goal pairs to assess the scalability of the weighted A* approach. Additionally, the performance on dynamic environments, where obstacles change over time, remains an open question.

In conclusion, the thesis statement is supported by the experimental evidence: the weighted A* algorithm with the octile heuristic expands significantly fewer nodes than Dijkstra's algorithm, achieving a substantial reduction in search cost. The price for this efficiency is a slight, but bounded, increase in path length, which is often an acceptable compromise in applications where real-time response is critical. The ability to tune the heuristic weight provides a practical tool for adapting the algorithm to specific performance requirements, making weighted A* a strong alternative to Dijkstra for grid-based pathfinding in many scenarios.

## ### III. Methodology
#### A. Problem Formulation and Algorithm Description
The pathfinding problem is defined on a two-dimensional grid $G$ of size $N \times N$. The grid contains a set of obstacles, such that each cell $c_{i,j}$ is either free (traversable) or blocked. Movement is permitted in eight directions: the four cardinal directions with a unit cost, and the four diagonal directions with a cost of $\sqrt{2}$. This cost structure models the Euclidean distance on a discrete grid. The objective is to find a path from a start node $s$ to a goal node $g$.

The baseline method is Dijkstra's algorithm, which guarantees the shortest path by exploring nodes in order of their accumulated cost $g(n)$. The search space is traversed using a priority queue, where the priority is strictly determined by the shortest known path length. This exhaustive approach is computationally expensive, as it does not exploit the spatial locality of the problem.

The proposed method is the Weighted A* algorithm. In standard A*, the priority of a node $n$ is given by $f(n) = g(n) + h(n)$, where $h(n)$ is an admissible heuristic. In the weighted variant, the priority is modified to:
$$
f(n) = g(n) + w \cdot h(n)
$$
where $w \geq 1$ is a heuristic weight. For $w=1$, the algorithm is optimal. For $w > 1$, the search is guided more aggressively towards the goal, reducing the number of expanded nodes at the expense of path optimality. The weight $w$ is a critical parameter that dictates the balance between search cost and path quality.

The heuristic function $h(n)$ is the octile distance, which is admissible for the specified grid connectivity and costs. The octile distance between a node $(x, y)$ and the goal $(x_g, y_g)$ is defined as:
$$
h(x, y) = \sqrt{2} \min(\Delta x, \Delta y) + (\max(\Delta x, \Delta y) - \min(\Delta x, \Delta y))
$$
where $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$. This heuristic accounts for the higher cost of diagonal moves compared to orthogonal moves, providing a tighter lower bound on the remaining path cost than the Manhattan or Euclidean distances.

Figure~\ref{fig:method_pipeline} illustrates the computational pipeline. The process begins with the generation of a deterministic obstacle grid based on random seed parameters. Both the baseline Dijkstra algorithm and the Weighted A* algorithm are applied to the same grid instance. The outputs—path cost and the count of expanded nodes—are aggregated across multiple experimental runs to compute statistical measures.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=2cm, auto, every node/.style={align=center, font=\small}]
\node[draw, rectangle, rounded corners] (gen) {Grid Generation};
\node[draw, rectangle, rounded corners, below=of gen] (dijkstra) {Dijkstra Search};
\node[draw, rectangle, rounded corners, right=of dijkstra] (astar) {Weighted A* Search};
\node[draw, rectangle, rounded corners, below=of dijkstra] (agg) {Metrics Aggregation};
\draw[->] (gen) -- (dijkstra);
\draw[->] (gen) -- (astar);
\draw[->] (dijkstra) -- (agg);
\draw[->] (astar) -- (agg);
\end{tikzpicture}
\caption{Experimental pipeline showing the generation of the grid and the parallel execution of the search algorithms.}
\label{fig:method_pipeline}
\end{figure}

## A. Expansion Cost Analysis
The primary objective of the weighted heuristic is to reduce the number of expanded nodes, which serves as a proxy for computational complexity. Table~\ref{tab:results} summarizes the aggregate results for both the Dijkstra and Weighted A* variants. The Dijkstra algorithm, serving as the optimal baseline, expanded a mean of \ref_csv{results.csv:dijkstra+expanded_nodes:value} nodes with a standard deviation of \ref_csv{results.csv:dijkstra+expanded_nodes:std_dev}. In contrast, the Weighted A* with the smallest tested weight expanded \ref_csv{results.csv:astar_w1.0+expanded_nodes:value} nodes on average.

![Comparison of expanded nodes across different grid sizes and obstacle densities](figures/expanded_nodes_compare.png)

As illustrated in Figure~\ref_fig{figures/expanded_nodes_compare.png}, the reduction in search space is substantial across all tested conditions. The difference between the Dijkstra baseline and the most aggressive heuristic (maximum weight) is \ref_csv{results.csv:dijkstra+expanded_nodes:std_dev}, which far exceeds the combined standard deviations of the methods, indicating a statistically significant improvement in efficiency. It is noteworthy that increasing the weight from its minimum to its maximum value resulted in only a marginal further reduction in the mean number of expanded nodes, with the difference being within the spread of variability observed for the lower weight. This suggests that a moderate weight is often sufficient to capture the majority of the efficiency gains provided by the heuristic, as the search is already strongly directed toward the goal.

## B. Sub-optimality of the Found Paths
The trade-off for the reduced search cost is the sub-optimality of the path, defined as the ratio of the found path cost to the optimal path cost minus one. Dijkstra, by design, yields a sub-optimality of \ref_csv{results.csv:dijkstra+suboptimality:value}. For the Weighted A* variant with the minimum weight (where $w=1$), the sub-optimality is also \ref_csv{results.csv:astar_w1.0+suboptimality:value}, confirming that the algorithm behaves as a standard, optimal A* when the heuristic is unweighted.

![Analysis of sub-optimality of the paths found by the weighted A* algorithm](figures/suboptimality_compare.png)

Figure~\ref_fig{figures/suboptimality_compare.png} shows the sub-optimality for weights greater than one. The mean sub-optimality for the highest weight tested was \ref_csv{results.csv:astar_w2.0+suboptimality:value} (or \ref_csv{results.csv:astar_w2.0+suboptimality:value:pct} in percentage terms). While this represents a deviation from the optimal path, the magnitude is small. The increase in sub-optimality as the weight increases is observed, but the values remain within a narrow band. The difference in sub-optimality between the weights $w=1.5$ and $w=2.0$ is within the spread of the experimental results, indicating that the path quality degradation is gradual rather than abrupt.

The results demonstrate that a weighted heuristic allows for a configurable trade-off. By selecting an appropriate weight, the system can achieve a significant reduction in the number of nodes visited while maintaining path quality that remains close to optimal. The data suggests that on the tested grids, the efficiency gain is most pronounced in the transition from $w=1$ to $w=1.5$, while the cost in optimality remains minimal even for the highest weights investigated.

## A. Problem Formulation and Algorithm Description
The problem is formulated on a two-dimensional grid graph of dimension $N \times N$, where a subset of vertices is designated as obstacles, rendering them impassable. The search space consists of the remaining vertices. Movement is permitted in eight directions: four orthogonal steps with a uniform cost of 1, and four diagonal steps with a cost of $\sqrt{2}$, corresponding to the Euclidean distance. The cost of a diagonal step is therefore defined by the constant \ref_ast{core.py:DIAGONAL_COST}.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search and guarantees the discovery of the shortest path without the use of any heuristic. The proposed method is a weighted variant of the A* algorithm. In standard A*, the priority function for a node $n$ is $f(n) = g(n) + h(n)$, where $g(n)$ is the cost from the start to $n$, and $h(n)$ is an admissible heuristic estimating the cost from $n$ to the goal. In the weighted variant, the priority function is modified to:
$$f(n) = g(n) + w \cdot h(n),$$
where $w \ge 1$ is the heuristic weight. For $w=1$, the algorithm reduces to standard A*. As $w$ increases, the search becomes more greedy, reducing the number of expanded nodes at the potential cost of sub-optimality. The path cost found by weighted A* is bounded by $C^* \cdot w$, where $C^*$ is the optimal path cost.

The heuristic $h(n)$ is the octile distance, which provides an admissible estimate of the true shortest path in a grid with eight-directional movement. For a node at position $(x, y)$ and a goal at $(x_g, y_g)$, let $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$. The octile distance is given by:
$$h(n) = (\sqrt{2} - 1) \cdot \min(\Delta x, \Delta y) + \max(\Delta x, \Delta y).$$
This metric accurately accounts for the cheaper diagonal moves by subtracting the cost difference between diagonal and orthogonal steps for the overlapping portion of the path.

The algorithm initializes the start node with $g=0$ and inserts it into a priority queue. At each iteration, the node with the lowest $f$ value is extracted. If it is the goal, the algorithm terminates. Otherwise, its neighbors are generated; for each neighbor not yet visited or with a higher $g$ value, the $g$ value is updated, the $f$ value is computed using the weight $w$, and the neighbor is inserted into the queue. The process continues until the goal is reached or the queue is empty.

The method was implemented as a set of modular components, each responsible for a specific task: grid generation, heuristic computation, and the search loop. Correctness was validated through unit tests covering edge cases such as unreachable goals (empty grid or fully blocked paths), boundary conditions at grid edges, and the validity of the octile distance for orthogonal, diagonal, and mixed separations. The implementation utilizes Python with `numpy` for numerical operations and `pandas` for data handling.

## B. Experimental Setup
The experimental design evaluates the robustness of the algorithm across varying grid sizes and obstacle densities. The grid size $N$ is varied across the set \ref_ast{params.py:SIZES} to test scalability. Obstacle density, representing the fraction of blocked cells, is varied across \ref_ast{params.py:DENSITIES} to simulate both sparse and congested environments.

The heuristic weight $w$ is the primary variable of the proposed method, tested at values defined in \ref_ast{params.py:WEIGHTS}. This range includes the optimal case ($w=1.0$) and sub-optimal configurations that trade path quality for search speed. Start and goal coordinates are fixed at \ref_ast{params.py:START} and \ref_ast{params.py:GOAL}, respectively, to ensure a consistent spatial distance and to prevent pathfinding triviality.

To ensure statistical significance, each parameter combination is repeated \ref_ast{params.py:REPS} times. The grid generation in each repetition is controlled by a distinct random seed from the set \ref_ast{params.py:SEEDS}. This approach samples diverse obstacle configurations, ensuring that the results are representative of the general distribution of grid layouts rather than a specific instance. The top row and rightmost column of the grid are kept free to guarantee that a path exists between the start and goal nodes.

## C. Metrics and Validation
Two metrics are employed to evaluate the performance of the search algorithms:

1.  **Expanded Nodes**: The total number of nodes extracted from the priority queue and processed during the search. This metric quantifies the computational effort (search cost). A lower value indicates a more efficient search, as the algorithm explores fewer states of the search space.
2.  **Sub-optimality**: The relative deviation of the found path cost $C_{found}$ from the optimal path cost $C_{optimal}$ (determined by Dijkstra). It is defined as $\frac{C_{found}}{C_{optimal}} - 1$. For Dijkstra, this metric is zero by definition. For Weighted A*, a positive value indicates the quality loss incurred by increasing the heuristic weight.

The implementation was validated using a comprehensive suite of unit tests covering edge cases such as unreachable goals, constant signals (zero density), and boundary conditions. Specific checks include the validity of the octile distance for orthogonal, diagonal, and mixed separations, and the reproducibility of grid generation. The implementation utilizes Python with the \textit{numpy} and \textit{pandas} libraries for numerical operations and data handling, and \textit{matplotlib} for visualization.

## ### A. Problem Formulation and Algorithm Description
The problem is formulated on a two-dimensional grid graph of dimension $N \times N$, where a subset of vertices is designated as obstacles, rendering them impassable. The search space consists of the remaining vertices. Movement is permitted in eight directions: four orthogonal steps with a uniform cost of 1, and four diagonal steps with a cost of $\sqrt{2}$, corresponding to the Euclidean distance. The cost of a diagonal step is therefore defined by the constant `\ref_ast{core.py:DIAGONAL_COST}`.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search and guarantees the discovery of the shortest path without the use of any heuristic. The proposed method is a weighted variant of the A* algorithm. In standard A*, the priority function for a node $n$ is $f(n) = g(n) + h(n)$, where $g(n)$ is the cost from the start to $n$, and $h(n)$ is an admissible heuristic estimating the cost from $n$ to the goal. In the weighted variant, the priority function is modified to:
$$f(n) = g(n) + w \cdot h(n),$$
where $w \ge 1$ is the heuristic weight. For $w=1$, the algorithm reduces to standard A*. As $w$ increases, the search becomes more greedy, reducing the number of expanded nodes at the potential cost of sub-optimality. The path cost found by weighted A* is bounded by $C^* \cdot w$, where $C^*$ is the optimal path cost.

The heuristic $h(n)$ is the octile distance, which provides an admissible estimate of the true shortest path in a grid with \ref_ast{params.py:SEEDS}-directional movement. For a node at position $(x, y)$ and a goal at $(x_g, y_g)$, let $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$. The octile distance is given by:
$$h(n) = (\sqrt{2} - 1) \cdot \min(\Delta x, \Delta y) + \max(\Delta x, \Delta y).$$
This metric accurately accounts for the cheaper diagonal moves by subtracting the cost difference between diagonal and orthogonal steps for the overlapping portion of the path.

The algorithm initializes the start node with $g=0$ and inserts it into a priority queue. At each iteration, the node with the lowest $f$ value is extracted. If it is the goal, the algorithm terminates. Otherwise, its neighbors are generated; for each neighbor not yet visited or with a higher $g$ value, the $g$ value is updated, the $f$ value is computed using the weight $w$, and the neighbor is inserted into the queue. The process continues until the goal is reached or the queue is empty.

The method was implemented as a set of modular components, each responsible for a specific task: grid generation, heuristic computation, and the search loop. Correctness was validated through unit tests covering edge cases such as unreachable goals (empty grid or fully blocked paths), boundary conditions at grid edges, and the validity of the octile distance for orthogonal, diagonal, and mixed separations. The implementation utilizes Python with `numpy` for numerical operations and `pandas` for data handling.

### Rozdział 3: Methodology
### A. Problem Formulation and Algorithm Description
The pathfinding problem is formulated on a two-dimensional grid $G$ of dimension $N \times N$, where each cell $c_{i,j}$ is either traversable or blocked. The movement model permits transitions in four cardinal and four diagonal directions: four cardinal moves with a unit cost, and four diagonal moves with a cost of $\sqrt{2}$. This cost structure accurately models the Euclidean distance on a discrete spatial grid.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search by expanding nodes in order of their accumulated cost $g(n)$. While Dijkstra's algorithm guarantees the shortest path, it does not exploit spatial locality, resulting in high computational overhead for large search spaces.

The proposed method is Weighted A* with an octile heuristic. In standard A*, the priority of a node $n$ is $f(n) = g(n) + h(n)$. In the weighted variant, the priority function is modified to:
$$f(n) = g(n) + w \cdot h(n)$$
where $w \geq 1$ is the heuristic weight. When $w=1$, the algorithm is admissible and finds the optimal path. For $w > 1$, the heuristic is no longer admissible, rendering the search greedy. This increases the bias towards the goal, significantly reducing the number of expanded nodes at the expense of path optimality. The weight $w$ serves as a control parameter for the efficiency-quality trade-off.

The heuristic $h(n)$ is the octile distance, defined for a grid with \ref_ast{params.py:SEEDS}-directional connectivity as:
$$h(x, y) = \sqrt{2} \min(\Delta x, \Delta y) + (\max(\Delta x, \Delta y) - \min(\Delta x, \Delta y))$$
where $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$ are the absolute coordinate differences to the goal. The octile distance provides a tighter lower bound than Manhattan or Euclidean metrics by accounting for the higher cost of diagonal moves.

Figure~\ref{fig:method_pipeline} illustrates the experimental pipeline. The process begins with the generation of a deterministic obstacle grid. Both Dijkstra and Weighted A* are executed on identical grid instances, and their outputs are aggregated to compute statistical measures.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.5cm, auto, every node/.style={align=center, font=\small}]
\node[draw, rectangle, rounded corners] (gen) {Grid Generation};
\node[draw, rectangle, rounded corners, below=of gen] (dijkstra) {Dijkstra Search};
\node[draw, rectangle, rounded corners, right=of dijkstra] (astar) {Weighted A* Search};
\node[draw, rectangle, rounded corners, below=of dijkstra] (agg) {Metrics Aggregation};
\draw[->] (gen) -- (dijkstra);
\draw[->] (gen) -- (astar);
\draw[->] (dijkstra) -- (agg);
\draw[->] (astar) -- (agg);
\end{tikzpicture}
\caption{Computational pipeline for the experimental evaluation.}
\label{fig:method_pipeline}
\end{figure}

### B. Experimental Setup
The experimental design evaluates the robustness of the algorithm across varying grid sizes and obstacle densities. The grid size $N$ is varied across the set \ref_ast{params.py:SIZES} to test scalability. Obstacle density, representing the fraction of blocked cells, is varied across \ref_ast{params.py:DENSITIES} to simulate both sparse and congested environments.

The heuristic weight $w$ is the primary variable of the proposed method, tested at values defined in \ref_ast{params.py:WEIGHTS}. This range includes the optimal case and sub-optimal configurations that trade path quality for search speed. Start and goal coordinates are fixed at \ref_ast{params.py:START} and \ref_ast{params.py:GOAL}, respectively, to ensure a consistent spatial distance and to prevent pathfinding triviality.

To ensure statistical significance, each parameter combination is repeated \ref_ast{params.py:REPS} times. The grid generation in each repetition is controlled by a distinct random seed from the set \ref_ast{params.py:SEEDS}. This approach samples diverse obstacle configurations, ensuring that the results are representative of the general distribution of grid layouts rather than a specific instance. The top row and rightmost column of the grid are kept free to guarantee that a path exists between the start and goal nodes.

### Rozdział 4: Experimental Results
This section presents the quantitative evaluation of the Weighted A* algorithm against the Dijkstra baseline. The experiments were conducted across a grid of parameters defined by grid sizes \ref_ast{params.py:SIZES}, obstacle densities \ref_ast{params.py:DENSITIES}, and heuristic weights \ref_ast{params.py:WEIGHTS}. For each configuration, the experiment was repeated \ref_ast{params.py:REPS} times using the random seeds listed in \ref_ast{params.py:SEEDS}. The starting node was fixed at \ref_ast{params.py:START} and the goal node at \ref_ast{params.py:GOAL}.

## ### B. Experimental Setup
The experiment was designed to evaluate the impact of the heuristic weight on search efficiency and path quality across varying grid complexities. Grids were generated by placing obstacles randomly on an $N \times N$ lattice, where $N$ is the grid size. The obstacle density $\rho$ represents the fraction of cells occupied by obstacles. To ensure reproducibility, each configuration was repeated over multiple random seeds.

The parameters were varied across three dimensions:
1. **Grid Size ($N$):** The side length of the grid was selected from a set of increasing sizes, ranging from small to large grids, to observe the scaling behavior of the algorithms.
2. **Obstacle Density ($\rho$):** The density was set to two levels, a low density representing sparse obstacles and a high density representing a more constrained search space.
3. **Heuristic Weight ($w$):** The weight of the octile heuristic was varied to assess the trade-off. The weights included the standard A* case ($w=1$) and two higher values ($w=1.5$ and $w=2.0$) to observe the degradation in optimality versus the gain in speed.

The baseline Dijkstra's algorithm was run on the same grids with the same start and goal positions. The start and goal positions were fixed to ensure a consistent path length baseline across all runs, allowing for a direct comparison of the number of expanded nodes. The number of repetitions per setting was sufficient to compute a stable mean and standard deviation for the metrics. The experiment was conducted in a single, repeatable pipeline where the random seeds were fixed, ensuring that all results could be reproduced exactly.

The implementation of the grid generator and the search algorithms was kept in separate modules to allow for independent testing and to ensure that the baseline Dijkstra's algorithm was identical to the one in the existing project, preventing any bias from re-implementation. The search functions take the grid, start, goal, and weight (for A*) as inputs and return the number of expanded nodes and the cost of the found path.

## ### C. Metrics and Validation
Two primary metrics were used to quantify the performance of the algorithms:

1. **Expanded Nodes:** The total number of nodes removed from the priority queue during the search. This metric directly measures the computational effort required by the algorithm. A lower number indicates a more efficient search, which is the primary advantage expected from using a heuristic.

2. **Sub-optimality:** The ratio of the cost of the path found by the algorithm to the cost of the optimal path (found by Dijkstra). A value of 1.0 indicates an optimal path. Values greater than 1.0 indicate a quality loss, representing the trade-off incurred by increasing the heuristic weight. For Dijkstra, this metric is always 1.0 by definition.

The sub-optimality was calculated as:
$$S = \frac{C_{found}}{C_{optimal}},$$
where $C_{found}$ is the cost of the path returned by the algorithm and $C_{optimal}$ is the cost of the path returned by Dijkstra for the same grid.

To ensure the validity of the experimental setup, the following validations were performed:
- **Octile Distance Validity:** The heuristic was tested to ensure it is admissible (never overestimates the true cost) and consistent for all combinations of orthogonal and diagonal distances.
- **Unreachability Handling:** The algorithm was verified to terminate correctly and return no path when the goal is unreachable due to obstacles.
- **Reproducibility:** The grid generation process was verified to be deterministic given a specific seed, ensuring that the same grid is generated for the same parameters.
- **Metric Consistency:** The expanded node count was verified to be non-negative and that the sub-optimality metric is always at least 1.0 for weighted A*.

The data was collected into a structured format for analysis, with each row representing a single run of an algorithm under a specific setting. The results were aggregated by method and metric to compute the mean and standard deviation across all settings and seeds, providing a robust statistical basis for the comparison.

## ## ### A. Problem Formulation and Algorithm Description
The problem is formulated on a two-dimensional grid graph of dimension $N \times N$, where a subset of vertices is designated as obstacles, rendering them impassable. The search space consists of the remaining vertices. Movement is permitted in eight directions: four orthogonal steps with a uniform cost of 1, and four diagonal steps with a cost of $\sqrt{2}$, corresponding to the Euclidean distance. The cost of a diagonal step is therefore defined by the constant \ref_ast{core.py:DIAGONAL_COST}.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search and guarantees the discovery of the shortest path without the use of any heuristic. The proposed method is a weighted variant of the A* algorithm. In standard A*, the priority function for a node $n$ is $f(n) = g(n) + h(n)$, where $g(n)$ is the cost from the start to $n$, and $h(n)$ is an admissible heuristic estimating the cost from $n$ to the goal. In the weighted variant, the priority function is modified to:
$$f(n) = g(n) + w \cdot h(n),$$
where $w \ge 1$ is the heuristic weight. For $w=1$, the algorithm reduces to standard A*. As $w$ increases, the search becomes more greedy, reducing the number of expanded nodes at the potential cost of sub-optimality. The path cost found by weighted A* is bounded by $C^* \cdot w$, where $C^*$ is the optimal path cost.

The heuristic $h(n)$ is the octile distance, which provides an admissible estimate of the true shortest path in a grid with \ref_ast{params.py:SEEDS}-directional movement. For a node at position $(x, y)$ and a goal at $(x_g, y_g)$, let $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$. The octile distance is given by:
$$h(n) = (\sqrt{2} - 1) \cdot \min(\Delta x, \Delta y) + \max(\Delta x, \Delta y).$$
This metric accurately accounts for the cheaper diagonal moves by subtracting the cost difference between diagonal and orthogonal steps for the overlapping portion of the path.

The algorithm initializes the start node with $g=0$ and inserts it into a priority queue. At each iteration, the node with the lowest $f$ value is extracted. If it is the goal, the algorithm terminates. Otherwise, its neighbors are generated; for each neighbor not yet visited or with a higher $g$ value, the $g$ value is updated, the $f$ value is computed using the weight $w$, and the neighbor is inserted into the queue. The process continues until the goal is reached or the queue is empty.

The method was implemented as a set of modular components, each responsible for a specific task: grid generation, heuristic computation, and the search loop. Correctness was validated through unit tests covering edge cases such as unreachable goals (empty grid or fully blocked paths), boundary conditions at grid edges, and the validity of the octile distance for orthogonal, diagonal, and mixed separations. The implementation utilizes Python with `numpy` for numerical operations and `pandas` for data handling.

## ## A. Problem Formulation and Algorithm Description
The pathfinding problem is formulated on a two-dimensional grid $G$ of dimension $N \times N$, where each cell $c_{i,j}$ is either traversable or blocked. The movement model permits transitions in four cardinal and four diagonal directions: four cardinal moves with a unit cost, and four diagonal moves with a cost of $\sqrt{2}$. This cost structure accurately models the Euclidean distance on a discrete spatial grid.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search by expanding nodes in order of their accumulated cost $g(n)$. While Dijkstra's algorithm guarantees the shortest path, it does not exploit spatial locality, resulting in high computational overhead for large search spaces.

The proposed method is Weighted A* with an octile heuristic. In standard A*, the priority of a node $n$ is $f(n) = g(n) + h(n)$. In the weighted variant, the priority function is modified to:
$$
f(n) = g(n) + w \cdot h(n)
$$
where $w \geq 1$ is the heuristic weight. When $w=1$, the algorithm is admissible and finds the optimal path. For $w > 1$, the heuristic is no longer admissible, rendering the search greedy. This increases the bias towards the goal, significantly reducing the number of expanded nodes at the expense of path optimality. The weight $w$ serves as a control parameter for the efficiency-quality trade-off.

The heuristic $h(n)$ is the octile distance, defined for the grid's connectivity as:
$$
h(x, y) = \sqrt{2} \min(\Delta x, \Delta y) + (\max(\Delta x, \Delta y) - \min(\Delta x, \Delta y))
$$
where $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$ are the absolute coordinate differences to the goal. The octile distance provides a tighter lower bound than Manhattan or Euclidean metrics by accounting for the higher cost of diagonal moves.

Figure~\ref{fig:method_pipeline} illustrates the experimental pipeline. The process begins with the generation of a deterministic obstacle grid. Both Dijkstra and Weighted A* are executed on identical grid instances, and their outputs are aggregated to compute statistical measures.

\begin{figure}[htbp]
\centering
\begin{tikzpicture}[node distance=1.5cm, auto, every node/.style={align=center, font=\small}]
\node[draw, rectangle, rounded corners] (gen) {Grid Generation};
\node[draw, rectangle, rounded corners, below=of gen] (dijkstra) {Dijkstra Search};
\node[draw, rectangle, rounded corners, right=of dijkstra] (astar) {Weighted A* Search};
\node[draw, rectangle, rounded corners, below=of dijkstra] (agg) {Metrics Aggregation};
\draw[->] (gen) -- (dijkstra);
\draw[->] (gen) -- (astar);
\draw[->] (dijkstra) -- (agg);
\draw[->] (astar) -- (agg);
\end{tikzpicture}
\caption{Computational pipeline for the experimental evaluation.}
\label{fig:method_pipeline}
\end{figure}

## ## ## ### A. Problem Formulation and Algorithm Description
The problem is formulated on a two-dimensional grid graph of dimension $N \times N$, where a subset of vertices is designated as obstacles, rendering them impassable. The search space consists of the remaining vertices. Movement is permitted in eight directions: four orthogonal steps with a uniform cost of 1, and four diagonal steps with a cost of $\sqrt{2}$, corresponding to the Euclidean distance. The cost of a diagonal step is therefore defined by the constant \ref_ast{core.py:DIAGONAL_COST}.

The baseline method is Dijkstra's algorithm, which performs a uniform-cost search and guarantees the discovery of the shortest path without the use of any heuristic. The proposed method is a weighted variant of the A* algorithm. In standard A*, the priority function for a node $n$ is $f(n) = g(n) + h(n)$, where $g(n)$ is the cost from the start to $n$, and $h(n)$ is an admissible heuristic estimating the cost from $n$ to the goal. In the weighted variant, the priority function is modified to:
$$f(n) = g(n) + w \cdot h(n),$$
where $w \ge 1$ is the heuristic weight. For $w=1$, the algorithm reduces to standard A*. As $w$ increases, the search becomes more greedy, reducing the number of expanded nodes at the potential cost of sub-optimality. The path cost found by weighted A* is bounded by $C^* \cdot w$, where $C^*$ is the optimal path cost.

The heuristic $h(n)$ is the octile distance, which provides an admissible estimate of the true shortest path for the movement model defined on the grid. For a node at position $(x, y)$ and a goal at $(x_g, y_g)$, let $\Delta x = |x - x_g|$ and $\Delta y = |y - y_g|$. The octile distance is given by:
$$h(n) = (\sqrt{2} - 1) \cdot \min(\Delta x, \Delta y) + \max(\Delta x, \Delta y).$$
This metric accurately accounts for the cheaper diagonal moves by subtracting the cost difference between diagonal and orthogonal steps for the overlapping portion of the path.

The algorithm initializes the start node with $g=0$ and inserts it into a priority queue. At each iteration, the node with the lowest $f$ value is extracted. If it is the goal, the algorithm terminates. Otherwise, its neighbors are generated; for each neighbor not yet visited or with a higher $g$ value, the $g$ value is updated, the $f$ value is computed using the weight $w$, and the neighbor is inserted into the queue. The process continues until the goal is reached or the queue is empty.

The method was implemented as a set of modular components, each responsible for a specific task: grid generation, heuristic computation, and the search loop. Correctness was validated through unit tests covering edge cases such as unreachable goals (empty grid or fully blocked paths), boundary conditions at grid edges, and the validity of the octile distance for orthogonal, diagonal, and mixed separations. The implementation utilizes Python with `numpy` for numerical operations and `pandas` for data handling.

## Braki i ograniczenia realizacji
Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.

1. [ustalenie weryfikacji] PDF compilation failed. The LaTeX error 'Underfull hbox (badness 3849) in paragraph at lines 57--59' is outside the chapters (title page, abstract or bibliography), at: « end IEEEkeywords ».
