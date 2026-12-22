"""Implements a directed acyclic task graph that orchestrates pipeline stages through dependency resolution, topological execution ordering, ready-node detection, status tracking, failure recording, and feedback-driven re-execution."""
import networkx as nx
from parameters import TASK_GRAPH_NODE_TYPES, MAX_PIPELINE_DEPTH, MAX_RETRIES
NODE_PENDING: str = 'pending'
NODE_DONE: str = 'done'
NODE_FAILED: str = 'failed'

class TaskGraph:
    """Directed acyclic task graph that orchestrates pipeline stages, resolves dependencies, tracks execution status, and supports feedback-driven re-execution of affected nodes."""
    nodes: dict
    graph: object
    max_retries: int
    max_depth: int

    def __init__(self) -> None:
        """Initialises per-instance mutable state to prevent cross-instance leakage."""
        self.nodes = {}
        self.graph = nx.DiGraph()
        self.max_retries = MAX_RETRIES
        self.max_depth = MAX_PIPELINE_DEPTH

    def add_node(self, node_id: str, stage_type: str, depends_on: list=None) -> None:
        """Registers a new task node in the graph with a given unique node_id and stage_type.

    Raises TypeError if node_id is not a non-empty string or stage_type is not a string.
    Raises ValueError if node_id already exists, stage_type is invalid, dependencies
    are unknown, the graph would exceed max_depth, or a cycle would be introduced.
    """
        if not isinstance(node_id, str) or not node_id:
            raise TypeError('node_id must be a non-empty string')
        if not isinstance(stage_type, str):
            raise TypeError('stage_type must be a string')
        from parameters import STAGES
        if stage_type not in TASK_GRAPH_NODE_TYPES and stage_type not in STAGES:
            raise ValueError(f"stage_type '{stage_type}' is not in TASK_GRAPH_NODE_TYPES or STAGES")
        if node_id in self.nodes:
            raise ValueError(f"node_id '{node_id}' already exists in the graph")
        if depends_on is None:
            depends_on = []
        for dep in depends_on:
            if dep not in self.nodes:
                raise ValueError(f"Dependency '{dep}' has not been added to the graph")
        if len(self.nodes) >= self.max_depth:
            raise ValueError(f'Cannot add node: graph has reached maximum depth ({self.max_depth})')
        for dep in depends_on:
            if dep == node_id:
                raise ValueError('Adding the node would introduce a self-loop cycle in the graph')
        self.nodes[node_id] = {'stage_type': stage_type, 'status': NODE_PENDING, 'depends_on': list(depends_on), 'error': '', 'retry_count': 0}
        self.graph.add_node(node_id)
        for dep in depends_on:
            self.graph.add_edge(dep, node_id)
        if not nx.is_directed_acyclic_graph(self.graph):
            self.graph.remove_node(node_id)
            del self.nodes[node_id]
            raise ValueError('Adding the node would introduce a cycle in the graph')
        memo: dict = {}
        depth = _compute_depth(node_id, self.graph, memo)
        if depth > self.max_depth:
            self.graph.remove_node(node_id)
            del self.nodes[node_id]
            raise ValueError(f"Adding node '{node_id}' would cause graph depth ({depth}) to exceed max_depth ({self.max_depth})")

    def add_edge(self, from_node: str, to_node: str) -> None:
        """Adds a directed dependency edge from from_node to to_node in the underlying graph, asserting that to_node depends on from_node completing first. Raises KeyError if either from_node or to_node does not exist in the graph. Raises ValueError if adding the edge would introduce a cycle. Raises TypeError if either argument is not a string."""
        if not isinstance(from_node, str) or not isinstance(to_node, str):
            raise TypeError('from_node and to_node must both be strings')
        if not self.graph.has_node(from_node):
            raise KeyError(f"Node '{from_node}' does not exist in the graph")
        if not self.graph.has_node(to_node):
            raise KeyError(f"Node '{to_node}' does not exist in the graph")
        self.graph.add_edge(from_node, to_node)
        if not nx.is_directed_acyclic_graph(self.graph):
            self.graph.remove_edge(from_node, to_node)
            raise ValueError(f"Adding edge '{from_node}' -> '{to_node}' would introduce a cycle in the graph")
        if from_node in self.nodes and to_node not in self.nodes[to_node]['depends_on']:
            self.nodes[to_node]['depends_on'].append(from_node)

    def topological_order(self) -> list:
        """Returns a list of node_id strings in a valid topological execution order consistent with all dependency edges. The order guarantees that every node appears after all of its prerequisites. Returns an empty list if the graph has no nodes. Raises ValueError if the graph contains a cycle (which would make a valid topological ordering impossible)."""
        if self.graph.number_of_nodes() == 0:
            return []
        try:
            return list(nx.topological_sort(self.graph))
        except nx.NetworkXUnfeasible:
            raise ValueError('Graph contains a cycle; valid topological ordering is impossible')

    def get_ready_nodes(self) -> list:
        """Returns a list of node_id strings for all nodes whose status is 'pending' and whose all prerequisite nodes (all direct dependencies in the graph) have status 'done'. The returned list preserves the relative order from topological_order(). Returns an empty list if no nodes are ready or all nodes are already done or failed."""
        topo_order = self.topological_order()
        ready: list = []
        for node_id in topo_order:
            node_data = self.nodes[node_id]
            if node_data['status'] != NODE_PENDING:
                continue
            predecessors = list(self.graph.predecessors(node_id))
            if all((self.nodes[p]['status'] == NODE_DONE for p in predecessors)):
                ready.append(node_id)
        return ready

    def mark_done(self, node_id: str) -> None:
        """Sets the status of the node identified by node_id to 'done', indicating successful completion. Any downstream nodes that depended on this node may become ready on subsequent calls to get_ready_nodes(). Raises KeyError if node_id does not exist in the graph. Raises ValueError if the node is already in 'done' state."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' does not exist in the graph")
        if self.nodes[node_id]['status'] == NODE_DONE:
            raise ValueError(f"Node '{node_id}' is already in 'done' state")
        self.nodes[node_id]['status'] = NODE_DONE

    def mark_failed(self, node_id: str, error: str) -> None:
        """Sets the status of the node identified by node_id to 'failed' and records the error string for diagnostics. If the number of failure attempts for this node is less than max_retries (from parameters), the node status is reset to 'pending' to allow re-execution; the error is still recorded. If the retry count has reached max_retries, the node remains in 'failed' state permanently. Raises KeyError if node_id does not exist. Raises TypeError if error is not a string."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' does not exist in the graph")
        if not isinstance(error, str):
            raise TypeError(f'error must be a string, got {type(error).__name__}')
        self.nodes[node_id]['retry_count'] += 1
        self.nodes[node_id]['error'] = error
        if self.nodes[node_id]['retry_count'] >= self.max_retries:
            self.nodes[node_id]['status'] = NODE_FAILED
        else:
            self.nodes[node_id]['status'] = NODE_PENDING

    def insert_feedback(self, nodes: list, target_ids: list) -> None:
        """Inserts feedback-driven re-execution into the graph.

        nodes is a list of node dictionaries, each containing at minimum 'node_id'
        (str) and 'stage_type' (str) keys, representing new feedback-processing task
        nodes to be added. target_ids is a list of existing node_id strings whose
        status should be reset to 'pending' so they are re-executed. New nodes are
        added to the graph; if any node_id in nodes already exists in the graph,
        its status is reset to 'pending' instead of creating a duplicate. Each new
        feedback node is made dependent on all nodes in target_ids. Target nodes with
        status 'done' or 'failed' are reset to 'pending'.

        Raises KeyError if any node_id in target_ids does not exist in the graph.
        Raises ValueError if any node in nodes lacks required keys.
        """
        for node in nodes:
            if 'node_id' not in node or 'stage_type' not in node:
                raise ValueError("Each feedback node must contain 'node_id' and 'stage_type' keys")
        for tid in target_ids:
            if tid not in self.nodes:
                raise KeyError(f"Target node '{tid}' does not exist in the graph")
        for target_id in target_ids:
            if self.nodes[target_id]['status'] in (NODE_DONE, NODE_FAILED):
                self.nodes[target_id]['status'] = NODE_PENDING
                self.nodes[target_id]['retry_count'] = 0
                self.nodes[target_id]['error'] = ''
        for node_info in nodes:
            node_id = node_info['node_id']
            stage_type = node_info['stage_type']
            if node_id in self.nodes:
                self.nodes[node_id]['status'] = NODE_PENDING
                self.nodes[node_id]['retry_count'] = 0
                self.nodes[node_id]['error'] = ''
                continue
            self.add_node(node_id, stage_type, depends_on=list(target_ids))

def _compute_depth(node_id: str, graph: object, memo: dict) -> int:
    """Recursively computes the longest path depth from a root node to node_id (inclusive)."""
    if node_id in memo:
        return memo[node_id]
    predecessors = list(graph.predecessors(node_id))
    if not predecessors:
        memo[node_id] = 1
        return 1
    max_pred_depth = max((_compute_depth(p, graph, memo) for p in predecessors))
    memo[node_id] = max_pred_depth + 1
    return memo[node_id]
