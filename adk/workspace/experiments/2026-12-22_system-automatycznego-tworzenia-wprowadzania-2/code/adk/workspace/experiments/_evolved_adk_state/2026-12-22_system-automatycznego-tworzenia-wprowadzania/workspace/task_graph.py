"""Defines the task DAG (directed acyclic graph) structure for multi-stage pipeline execution, providing TaskNode for individual task metadata and TaskGraph for dependency management, topological ordering, and ready-node identification."""
MAX_GRAPH_SIZE: int = 100
NODE_STATUS_PENDING: str = 'pending'
NODE_STATUS_DONE: str = 'done'
NODE_STATUS_FAILED: str = 'failed'
NODE_STATUS_RUNNING: str = 'running'

class TaskNode:
    """A single task in the DAG, holding its identifier, a task-type label, arbitrary metadata, and an execution status."""
    node_id: str
    task_type: str
    metadata: dict
    status: str

    def __init__(self, node_id: str, task_type: str, metadata: dict={}, status: str=NODE_STATUS_PENDING) -> None:
        """Initialises a TaskNode with a unique string node_id, a task_type label (e.g. 'code_generation', 'documentation', 'verification'), an optional metadata dict for any payload, and an initial status drawn from the NODE_STATUS_* constants (default NODE_STATUS_PENDING). The status field is mutable so the pipeline can update it as execution progresses. If metadata is not provided an empty dict is used."""
        self.node_id = node_id
        self.task_type = task_type
        self.metadata = metadata
        self.status = status

class TaskGraph:
    """A directed acyclic graph of TaskNode objects managing inter-task dependencies, topological ordering, and readiness queries for multi-stage pipeline execution."""
    nodes: dict
    edges: list

    def __init__(self) -> None:
        """Initialises an empty TaskGraph. The nodes dict maps node_id (str) to its TaskNode. The edges list contains (from_id, to_id) tuples of str, where from_id must be a predecessor of to_id (i.e. from_id must complete before to_id can start). Both start empty."""
        self.nodes: dict[str, TaskNode] = {}
        self.edges: list[tuple[str, str]] = []

    def add_node(self, node: TaskNode) -> None:
        """Adds a TaskNode to the graph, indexed by its node_id. Raises ValueError if a node with the same node_id already exists in the graph. After insertion the node is accessible via nodes[node.node_id]."""
        from parameters import MAX_GRAPH_SIZE as _MAX_GRAPH_SIZE
        if node.node_id in self.nodes:
            raise ValueError(f"Node with node_id '{node.node_id}' already exists in the graph.")
        if len(self.nodes) >= _MAX_GRAPH_SIZE:
            raise ValueError(f'Cannot add node: graph has reached the maximum size of {_MAX_GRAPH_SIZE}.')
        self.nodes[node.node_id] = node

    def add_edge(self, from_id: str, to_id: str) -> None:
        """Adds a directed dependency edge from from_id to to_id, meaning from_id must execute before to_id. Both identifiers must already exist as nodes in the graph; raises KeyError otherwise. Raises ValueError if the addition would create a cycle (the graph must remain a DAG). Duplicate edges are silently ignored."""
        if from_id not in self.nodes:
            raise KeyError(f"Node '{from_id}' not found in the graph.")
        if to_id not in self.nodes:
            raise KeyError(f"Node '{to_id}' not found in the graph.")
        if (from_id, to_id) in self.edges:
            return
        successors: dict[str, set[str]] = {nid: set() for nid in self.nodes}
        for f, t in self.edges:
            successors[f].add(t)
        stack = [to_id]
        visited: set[str] = set()
        while stack:
            current = stack.pop()
            if current == from_id:
                raise ValueError(f"Adding edge '{from_id}' -> '{to_id}' would create a cycle in the graph.")
            if current not in visited:
                visited.add(current)
                for successor in successors[current]:
                    stack.append(successor)
        self.edges.append((from_id, to_id))

    def topological_order(self) -> list[str]:
        """Returns a list of node_id strings (str) in a valid topological execution order such that every predecessor appears before its successor. If the graph contains multiple valid orderings the returned order is deterministic (ties broken by lexicographic node_id). Raises ValueError if the graph contains a cycle. Returns an empty list if the graph has no nodes."""
        import heapq
        if not self.nodes:
            return []
        in_degree: dict[str, int] = {nid: 0 for nid in self.nodes}
        successors: dict[str, list[str]] = {nid: [] for nid in self.nodes}
        for from_id, to_id in self.edges:
            successors[from_id].append(to_id)
            in_degree[to_id] += 1
        heap: list[str] = []
        for nid in self.nodes:
            if in_degree[nid] == 0:
                heap.append(nid)
        heapq.heapify(heap)
        result: list[str] = []
        while heap:
            current = heapq.heappop(heap)
            result.append(current)
            for succ in successors[current]:
                in_degree[succ] -= 1
                if in_degree[succ] == 0:
                    heapq.heappush(heap, succ)
        if len(result) != len(self.nodes):
            raise ValueError('The graph contains a cycle and cannot be topologically sorted.')
        return result

    def get_ready_nodes(self) -> list[str]:
        """Returns a list of node_id strings (str) for all nodes whose status is NODE_STATUS_PENDING and whose all predecessors (via incoming edges) have status NODE_STATUS_DONE. The returned list is sorted lexicographically for determinism. Returns an empty list if no nodes are ready."""
        predecessors: dict[str, set[str]] = {node_id: set() for node_id in self.nodes}
        for from_id, to_id in self.edges:
            predecessors[to_id].add(from_id)
        ready_nodes: list[str] = []
        for node_id, node in self.nodes.items():
            if node.status != NODE_STATUS_PENDING:
                continue
            node_predecessors = predecessors[node_id]
            all_predecessors_done = True
            for pred_id in node_predecessors:
                pred_node = self.nodes[pred_id]
                if pred_node.status != NODE_STATUS_DONE:
                    all_predecessors_done = False
                    break
            if all_predecessors_done:
                ready_nodes.append(node_id)
        ready_nodes.sort()
        return ready_nodes

    def get_node(self, node_id: str) -> TaskNode:
        """Returns the TaskNode associated with the given node_id. Raises KeyError if the node_id does not exist in the graph."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' not found in the graph.")
        return self.nodes[node_id]

    def get_predecessors(self, node_id: str) -> list:
        """Returns a list of node_id strings (str) that are direct predecessors of the given node (i.e. all nodes with an edge pointing to node_id). Returns an empty list if the node has no predecessors or is the root of the graph. Raises KeyError if node_id does not exist."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' not found in the graph.")
        predecessors: list[str] = []
        for from_id, to_id in self.edges:
            if to_id == node_id:
                predecessors.append(from_id)
        predecessors.sort()
        return predecessors

    def get_successors(self, node_id: str) -> list:
        """Returns a list of node_id strings (str) that are direct successors of the given node (i.e. all nodes that have an edge from node_id). Returns an empty list if the node has no successors or is a leaf. Raises KeyError if node_id does not exist."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' not found in the graph.")
        successors: list[str] = []
        for from_id, to_id in self.edges:
            if from_id == node_id:
                successors.append(to_id)
        successors.sort()
        return successors

    def is_terminal_node(self, node_id: str) -> bool:
        """Returns True if the node has no outgoing edges (no successors), i.e. it is a leaf in the DAG. Raises KeyError if node_id does not exist."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' not found in the graph.")
        for from_id, to_id in self.edges:
            if from_id == node_id:
                return False
        return True

    def node_count(self) -> int:
        """Returns the total number of nodes currently in the graph. Returns 0 if the graph is empty."""
        return len(self.nodes)
