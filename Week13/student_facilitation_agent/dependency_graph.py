"""Build and validate the registration workflow's dependency DAG."""
import networkx as nx

TASKS = [
    "identify_student",
    "retrieve_transcript",
    "retrieve_course",
    "retrieve_policy",
    "check_prerequisites",
    "check_restrictions",
    "check_availability",
    "determine_eligibility",
    "generate_response",
]

def build_graph() -> nx.DiGraph:
    """Create edges from prerequisite task to dependent task."""
    graph = nx.DiGraph()
    graph.add_nodes_from(TASKS)
    graph.add_edges_from([
        ("identify_student", "retrieve_transcript"),
        ("retrieve_transcript", "check_prerequisites"),
        ("retrieve_course", "check_prerequisites"),
        ("retrieve_transcript", "check_restrictions"),
        ("retrieve_policy", "check_restrictions"),
        ("retrieve_course", "check_availability"),
        ("retrieve_policy", "check_availability"),
        ("check_prerequisites", "determine_eligibility"),
        ("check_restrictions", "determine_eligibility"),
        ("check_availability", "determine_eligibility"),
        ("determine_eligibility", "generate_response"),
    ])
    return graph

def show_independent_tasks(graph: nx.DiGraph) -> list[str]:
    """Tasks with no incoming edges are ready at the start."""
    independent = [node for node in graph.nodes if graph.in_degree(node) == 0]
    print("Tasks that can start independently:", independent)
    return independent

def demonstrate_cycle_detection() -> None:
    """Add a deliberately wrong edge, detect the cycle, then remove it."""
    graph = build_graph()
    print("\n--- Valid DAG ---")
    print("Is DAG:", nx.is_directed_acyclic_graph(graph))
    print("Execution order:", list(nx.topological_sort(graph)))
    show_independent_tasks(graph)

    # Incorrect: response generation cannot be a prerequisite of transcript retrieval.
    wrong_edge = ("generate_response", "retrieve_transcript")
    graph.add_edge(*wrong_edge)

    print("\n--- After adding incorrect dependency ---")
    print("Is DAG:", nx.is_directed_acyclic_graph(graph))
    try:
        print("Execution order:", list(nx.topological_sort(graph)))
    except nx.NetworkXUnfeasible:
        print("Cannot produce an execution order: cycle detected.")

    try:
        cycle = nx.find_cycle(graph, orientation="original")
        print("Detected cycle:", cycle)
    except nx.NetworkXNoCycle:
        print("No cycle found.")

    # Repair the graph by removing the incorrect edge.
    graph.remove_edge(*wrong_edge)
    print("\n--- After removing incorrect dependency ---")
    print("Is DAG:", nx.is_directed_acyclic_graph(graph))
    print("Valid execution order:", list(nx.topological_sort(graph)))

if __name__ == "__main__":
    demonstrate_cycle_detection()
